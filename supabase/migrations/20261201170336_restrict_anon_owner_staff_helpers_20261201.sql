-- Restrict owner/staff helper RPCs to authenticated sessions.
begin;
revoke execute on function public.is_owner() from public;
revoke execute on function public.is_staff() from public;
grant execute on function public.is_owner() to authenticated, service_role;
grant execute on function public.is_staff() to authenticated, service_role;
commit;