alter table public.orders
  add column if not exists customer_contact text not null default '';

alter table public.orders
  add column if not exists telegram_notified_at timestamptz;
