create table if not exists public.store_content (
 id uuid primary key default gen_random_uuid(),
 content_type text not null check(content_type in ('news','banner')),
 title varchar(120) not null, body varchar(700) not null default '',
 image_url text, link_url text, sort_order integer not null default 0,
 active boolean not null default true, created_at timestamptz not null default now(),
 updated_at timestamptz not null default now()
);
alter table public.store_content enable row level security;
drop policy if exists "public read active store content" on public.store_content;
create policy "public read active store content" on public.store_content for select to anon,authenticated
using(active=true or exists(select 1 from public.profiles p where p.id=auth.uid() and p.role='owner'));
drop policy if exists "owner manage store content" on public.store_content;
create policy "owner manage store content" on public.store_content for all to authenticated
using(exists(select 1 from public.profiles p where p.id=auth.uid() and p.role='owner'))
with check(exists(select 1 from public.profiles p where p.id=auth.uid() and p.role='owner'));
grant select on public.store_content to anon,authenticated;
grant insert,update,delete on public.store_content to authenticated;
create index if not exists store_content_public_order_idx on public.store_content(active,content_type,sort_order,created_at desc);