-- KIX Store RLS and owner-transfer hardening.
-- Additive only: no customer or order records are modified.
begin;

-- Replace the removed legacy JWT role setting with the hardened service-context helper.
create or replace function public.transfer_store_ownership(p_old_owner_id uuid, p_new_owner_id uuid)
returns void language plpgsql security invoker set search_path = public
as $$
declare v_rows integer;
begin
  if not public.is_service_context() then
    raise exception 'عملية نقل الملكية تتطلب صلاحية خادم موثوقة.';
  end if;
  if p_old_owner_id is null or p_new_owner_id is null or p_old_owner_id = p_new_owner_id then
    raise exception 'بيانات نقل الملكية غير صحيحة.';
  end if;
  update public.profiles set role = 'manager' where id = p_old_owner_id and role = 'owner';
  get diagnostics v_rows = row_count;
  if v_rows <> 1 then raise exception 'المالك الحالي لم يعد مالكاً لهذا المتجر.'; end if;
  update public.profiles set role = 'owner' where id = p_new_owner_id and role in ('customer', 'manager');
  get diagnostics v_rows = row_count;
  if v_rows <> 1 then raise exception 'الحساب الجديد غير موجود أو لا يمكن تعيينه مالكاً.'; end if;
end;
$$;
revoke all on function public.transfer_store_ownership(uuid, uuid) from public, anon, authenticated;
grant execute on function public.transfer_store_ownership(uuid, uuid) to service_role;

-- The storefront and create-order function already support this local transfer method.
-- Align database constraints so the order is not rejected after customer checkout.
alter table public.orders drop constraint if exists orders_payment_method_check;
alter table public.orders add constraint orders_payment_method_check
  check (payment_method = any (array['asiacell'::text,'asiacell_card'::text,'superqi'::text,'dizly'::text,'swiftpay'::text]));
alter table public.payment_transactions drop constraint if exists payment_transactions_method_check;
alter table public.payment_transactions add constraint payment_transactions_method_check
  check (method = any (array['asiacell'::text,'asiacell_card'::text,'superqi'::text,'dizly'::text,'swiftpay'::text]));

-- Category deletion must not silently detach products from their category.
alter table public.products drop constraint if exists products_category_id_fkey;
alter table public.products add constraint products_category_id_fkey
  foreign key (category_id) references public.categories(id) on delete restrict;

-- Public SELECT policies must not call is_staff(), whose anon EXECUTE privilege is revoked.
drop policy if exists "public read active categories" on public.categories;
drop policy if exists "staff manage categories" on public.categories;
create policy "public read active categories" on public.categories for select to anon using (active = true);
create policy "authenticated read categories" on public.categories for select to authenticated
  using (active = true or (select public.has_staff_permission('manage_products')));
create policy "staff insert categories" on public.categories for insert to authenticated
  with check (public.has_staff_permission('manage_products'));
create policy "staff update categories" on public.categories for update to authenticated
  using (public.has_staff_permission('manage_products')) with check (public.has_staff_permission('manage_products'));
create policy "staff delete categories" on public.categories for delete to authenticated
  using (public.has_staff_permission('manage_products'));

drop policy if exists "public read active products" on public.products;
create policy "public read active products" on public.products for select to anon using (active = true);
create policy "authenticated read products" on public.products for select to authenticated
  using (active = true or (select public.has_staff_permission('manage_products')) or (select public.has_staff_permission('edit_prices')));

-- Consolidate customer and staff SELECT permissions into one policy per table.
drop policy if exists "customers read own orders" on public.orders;
drop policy if exists "staff read orders" on public.orders;
create policy "authenticated read permitted orders" on public.orders for select to authenticated
  using (customer_id = (select auth.uid()) or (select public.has_staff_permission('manage_orders')));

drop policy if exists "customers read own order items" on public.order_items;
drop policy if exists "staff read order items" on public.order_items;
create policy "authenticated read permitted order items" on public.order_items for select to authenticated
  using (exists (
    select 1 from public.orders o
    where o.id = order_items.order_id
      and (o.customer_id = (select auth.uid()) or (select public.has_staff_permission('manage_orders')))
  ));

-- has_staff_permission() already returns true for the owner, so the separate owner policy is redundant.
drop policy if exists "owners read payment transactions" on public.payment_transactions;

-- Keep public settings readable, but split owner writes from SELECT to avoid overlapping policies.
drop policy if exists "owner manage payment settings" on public.site_settings;
drop policy if exists "public read payment settings" on public.site_settings;
create policy "public read payment settings" on public.site_settings for select to anon, authenticated using (true);
create policy "owner insert payment settings" on public.site_settings for insert to authenticated
  with check ((select public.is_owner()));
create policy "owner update payment settings" on public.site_settings for update to authenticated
  using ((select public.is_owner())) with check ((select public.is_owner()));
create policy "owner delete payment settings" on public.site_settings for delete to authenticated
  using ((select public.is_owner()));

insert into public.site_settings(key, value) values ('usd_iqd_rate', '1552') on conflict (key) do nothing;

drop policy if exists "public read approved store reviews" on public.store_reviews;
create policy "public read approved store reviews" on public.store_reviews for select to anon using (approved = true);
create policy "authenticated read store reviews" on public.store_reviews for select to authenticated
  using (approved = true or (select public.is_staff()));

-- Separate store-content reads from owner writes to avoid overlapping permissive SELECT policies.
drop policy if exists "owner manage store content" on public.store_content;
drop policy if exists "public read active store content" on public.store_content;
create policy "public read active store content" on public.store_content for select to anon using (active = true);
create policy "authenticated read store content" on public.store_content for select to authenticated
  using (active = true or (select public.is_owner()));
create policy "owner insert store content" on public.store_content for insert to authenticated
  with check ((select public.is_owner()));
create policy "owner update store content" on public.store_content for update to authenticated
  using ((select public.is_owner())) with check ((select public.is_owner()));
create policy "owner delete store content" on public.store_content for delete to authenticated
  using ((select public.is_owner()));

commit;
