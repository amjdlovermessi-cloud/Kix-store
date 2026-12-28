alter table public.orders drop constraint if exists orders_payment_method_check;
alter table public.orders add constraint orders_payment_method_check
check (payment_method = any (array['asiacell'::text,'superqi'::text,'dizly'::text,'swiftpay'::text]));
alter table public.orders
  add column if not exists payment_status text not null default 'awaiting_payment',
  add column if not exists payment_provider_reference text,
  add column if not exists paid_at timestamptz;
alter table public.orders drop constraint if exists orders_payment_status_check;
alter table public.orders add constraint orders_payment_status_check
check (payment_status = any (array['awaiting_payment'::text,'under_review'::text,'paid'::text,'rejected'::text,'refunded'::text]));
create table if not exists public.payment_transactions (
  id uuid primary key default gen_random_uuid(),
  order_id uuid not null references public.orders(id) on delete cascade,
  provider text not null check (provider in ('local_transfer','swiftpay')),
  method text not null check (method in ('asiacell','superqi','dizly','swiftpay')),
  amount_iqd bigint not null check (amount_iqd > 0),
  currency text not null default 'IQD' check (currency in ('IQD','USD')),
  status text not null default 'awaiting_payment' check (status in ('awaiting_payment','under_review','paid','rejected','refunded','failed')),
  receipt_path text, provider_reference text, idempotency_key text unique,
  provider_payload jsonb not null default '{}'::jsonb,
  reviewed_by uuid references auth.users(id), reviewed_at timestamptz, rejection_reason text,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  unique(order_id)
);
create index if not exists payment_transactions_status_created_idx on public.payment_transactions(status, created_at desc);
create index if not exists payment_transactions_order_idx on public.payment_transactions(order_id);
alter table public.payment_transactions enable row level security;
revoke all on public.payment_transactions from anon, authenticated;
grant select on public.payment_transactions to authenticated;
drop policy if exists "staff read payment transactions" on public.payment_transactions;
create policy "staff read payment transactions" on public.payment_transactions for select to authenticated
using (public.has_staff_permission('manage_orders'));
drop policy if exists "owners read payment transactions" on public.payment_transactions;
create policy "owners read payment transactions" on public.payment_transactions for select to authenticated
using (exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role = 'owner'));
comment on table public.payment_transactions is 'KIX payment ledger. Provider API credentials and callbacks are intentionally not configured until the final integration phase.';
