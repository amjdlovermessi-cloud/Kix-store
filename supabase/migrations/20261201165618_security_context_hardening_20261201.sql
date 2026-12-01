-- KIX Store production hardening, corrected SECURITY DEFINER context checks.
-- Additive: does not modify customer or order records.
begin;

create or replace function public.is_service_context()
returns boolean
language sql
stable
security invoker
set search_path = pg_catalog
as $$
  select
    coalesce(nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'role', '') = 'service_role'
    or session_user in ('postgres', 'supabase_admin');
$$;
revoke all on function public.is_service_context() from public;
grant execute on function public.is_service_context() to authenticated, service_role;

create or replace function public.enforce_staff_order_fields()
returns trigger language plpgsql security invoker
set search_path = pg_catalog, public as $$
begin
  if public.is_service_context() then return new; end if;
  if not public.is_owner()
     and (to_jsonb(new) - 'status' - 'updated_at') is distinct from (to_jsonb(old) - 'status' - 'updated_at') then
    raise exception 'يمكن للأدمن تعديل حالة الطلب فقط.';
  end if;
  return new;
end;
$$;

create or replace function public.enforce_staff_product_fields()
returns trigger language plpgsql security invoker
set search_path = pg_catalog, public as $$
begin
  if public.is_service_context() then return new; end if;
  if not public.is_owner()
     and public.has_staff_permission('edit_prices')
     and not public.has_staff_permission('manage_products') then
    if (to_jsonb(new) - 'price_iqd' - 'updated_at') is distinct from (to_jsonb(old) - 'price_iqd' - 'updated_at') then
      raise exception 'ليس لديك صلاحية تعديل بيانات المنتج، يمكنك تعديل السعر فقط.';
    end if;
  end if;
  return new;
end;
$$;

-- Trigger runs with caller privileges. A SECURITY DEFINER trigger here would make current_user
-- equal to the function owner and could falsely identify every call as trusted server context.
create or replace function public.guard_profile_role()
returns trigger language plpgsql security invoker
set search_path = pg_catalog, public as $$
begin
  if public.is_service_context() then return new; end if;
  if tg_op = 'INSERT' then
    if new.role is distinct from 'customer' and not public.is_owner() then
      raise exception 'غير مسموح بتحديد الصلاحيات.';
    end if;
  elsif new.role is distinct from old.role and not public.is_owner() then
    raise exception 'غير مسموح بتغيير الصلاحيات.';
  end if;
  return new;
end;
$$;
drop trigger if exists guard_profile_role on public.profiles;
create trigger guard_profile_role before insert or update on public.profiles
for each row execute function public.guard_profile_role();

-- Limit receipt visibility to staff who can manage orders, not every staff member.
drop policy if exists "staff view payment receipts" on storage.objects;
drop policy if exists "staff read payment receipts" on storage.objects;
create policy "staff read payment receipts" on storage.objects for select to authenticated
using (bucket_id = 'payment-receipts' and public.has_staff_permission('manage_orders'));

-- Internal legacy helpers are not public RPC endpoints. Visit events use the service-role Edge Function.
do $$
begin
  if to_regprocedure('public.increment_store_visit(uuid)') is not null then
    execute 'revoke execute on function public.increment_store_visit(uuid) from public, anon, authenticated';
  end if;
  if to_regprocedure('public.handle_new_user()') is not null then
    execute 'revoke execute on function public.handle_new_user() from public, anon, authenticated';
  end if;
end
$$;

commit;
