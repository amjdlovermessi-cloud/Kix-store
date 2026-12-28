drop policy if exists "Admins manage coupons" on public.coupons;
create policy "Owners and admins manage coupons" on public.coupons
for all to authenticated
using (exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role in ('owner','admin')))
with check (exists (select 1 from public.profiles p where p.id = (select auth.uid()) and p.role in ('owner','admin')));
