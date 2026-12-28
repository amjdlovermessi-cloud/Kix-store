-- Optional customer accounts, customer purchase attribution, and owner-only leaderboards.
alter table public.orders add column if not exists customer_id uuid references auth.users(id) on delete set null;
create index if not exists orders_customer_created_idx on public.orders(customer_id, created_at desc) where customer_id is not null;
alter table public.store_visit_events add column if not exists user_id uuid references auth.users(id) on delete set null;
create unique index if not exists store_visit_events_user_day_uidx on public.store_visit_events(user_id, visit_day) where user_id is not null;
drop policy if exists "customers read own orders" on public.orders;
create policy "customers read own orders" on public.orders for select to authenticated using (customer_id = (select auth.uid()));
drop policy if exists "customers read own order items" on public.order_items;
create policy "customers read own order items" on public.order_items for select to authenticated using (
  exists (select 1 from public.orders o where o.id = order_items.order_id and o.customer_id = (select auth.uid()))
);
revoke all on table public.store_visit_events from anon, authenticated;
grant select on table public.store_visit_events to authenticated;
drop policy if exists "owner read store visit events" on public.store_visit_events;
create policy "owner read store visit events" on public.store_visit_events for select to authenticated using (public.is_owner());
insert into public.site_settings(key, value)
values ('announcement_messages', E'✦ أهلاً بك في KIX | عالمك الرقمي في مكان واحد\n⚡ عروض ومنتجات رقمية متجددة'),
       ('announcement_active', 'true'), ('announcement_speed', '32')
on conflict (key) do nothing;
create or replace function public.get_store_leaderboards(p_since timestamptz default null)
returns jsonb language plpgsql stable security invoker set search_path = public, pg_temp
as $$
declare result jsonb;
begin
  if not public.is_owner() then raise insufficient_privilege using message = 'Owner access required'; end if;
  with
  visit_rank as (
    select p.id, coalesce(nullif(p.display_name, ''), 'زبون') as display_name, count(*)::bigint as visits, max(v.created_at) as last_visit
    from public.store_visit_events v join public.profiles p on p.id = v.user_id
    where v.user_id is not null and (p_since is null or v.created_at >= p_since)
    group by p.id, p.display_name order by visits desc, last_visit desc limit 10
  ),
  buyer_rank as (
    select p.id, coalesce(nullif(p.display_name, ''), 'زبون') as display_name, count(o.id)::bigint as purchases, coalesce(sum(o.total_iqd), 0)::bigint as spent_iqd
    from public.profiles p join public.orders o on o.customer_id = p.id
    where o.status in ('paid','processing','completed') and (p_since is null or o.created_at >= p_since)
    group by p.id, p.display_name order by purchases desc, spent_iqd desc limit 10
  ),
  spender_rank as (
    select p.id, coalesce(nullif(p.display_name, ''), 'زبون') as display_name, coalesce(sum(o.total_iqd), 0)::bigint as spent_iqd, count(o.id)::bigint as purchases
    from public.profiles p join public.orders o on o.customer_id = p.id
    where o.status in ('paid','processing','completed') and (p_since is null or o.created_at >= p_since)
    group by p.id, p.display_name order by spent_iqd desc, purchases desc limit 10
  ),
  product_rank as (
    select i.product_name, sum(i.quantity)::bigint as units_sold, sum(i.quantity * i.unit_price_iqd)::bigint as revenue_iqd
    from public.order_items i join public.orders o on o.id = i.order_id
    where o.status in ('paid','processing','completed') and (p_since is null or o.created_at >= p_since)
    group by i.product_name order by units_sold desc, revenue_iqd desc limit 10
  )
  select jsonb_build_object(
    'totals', jsonb_build_object(
      'visits', (select count(*) from public.store_visit_events v where p_since is null or v.created_at >= p_since),
      'unique_visitors', (select count(distinct coalesce(v.user_id::text, v.visitor_token::text)) from public.store_visit_events v where p_since is null or v.created_at >= p_since),
      'registered_customers', (select count(*) from public.profiles p where p.role = 'customer' and (p_since is null or p.created_at >= p_since)),
      'purchases', (select count(*) from public.orders o where o.status in ('paid','processing','completed') and (p_since is null or o.created_at >= p_since)),
      'products_sold', (select coalesce(sum(i.quantity),0) from public.order_items i join public.orders o on o.id=i.order_id where o.status in ('paid','processing','completed') and (p_since is null or o.created_at >= p_since)),
      'revenue_iqd', (select coalesce(sum(o.total_iqd),0) from public.orders o where o.status in ('paid','processing','completed') and (p_since is null or o.created_at >= p_since))
    ),
    'top_visitors', coalesce((select jsonb_agg(to_jsonb(x)) from visit_rank x), '[]'::jsonb),
    'top_buyers', coalesce((select jsonb_agg(to_jsonb(x)) from buyer_rank x), '[]'::jsonb),
    'top_spenders', coalesce((select jsonb_agg(to_jsonb(x)) from spender_rank x), '[]'::jsonb),
    'top_products', coalesce((select jsonb_agg(to_jsonb(x)) from product_rank x), '[]'::jsonb)
  ) into result;
  return result;
end;
$$;
revoke all on function public.get_store_leaderboards(timestamptz) from public, anon;
grant execute on function public.get_store_leaderboards(timestamptz) to authenticated;
