create table if not exists public.coupons (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  discount_type text not null check (discount_type in ('percent','fixed')),
  discount_value bigint not null check (discount_value > 0),
  min_order_iqd bigint not null default 0 check (min_order_iqd >= 0),
  max_discount_iqd bigint null check (max_discount_iqd is null or max_discount_iqd > 0),
  starts_at timestamptz null,
  expires_at timestamptz null,
  usage_limit integer null check (usage_limit is null or usage_limit > 0),
  usage_count integer not null default 0 check (usage_count >= 0),
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint coupons_code_format check (code = upper(trim(code)) and code ~ '^[A-Z0-9_-]{3,32}$'),
  constraint coupons_dates_valid check (starts_at is null or expires_at is null or starts_at < expires_at)
);
alter table public.orders add column if not exists coupon_code text;
alter table public.orders add column if not exists discount_iqd bigint not null default 0 check (discount_iqd >= 0);
alter table public.orders add column if not exists subtotal_iqd bigint;
update public.orders set subtotal_iqd = total_iqd where subtotal_iqd is null;
alter table public.orders alter column subtotal_iqd set not null;
alter table public.coupons enable row level security;
revoke all on public.coupons from anon, authenticated;
grant select, insert, update, delete on public.coupons to authenticated;
create policy "Admins manage coupons" on public.coupons
for all to authenticated
using (exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'admin'))
with check (exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'admin'));
create index if not exists coupons_active_code_idx on public.coupons (code) where active = true;
