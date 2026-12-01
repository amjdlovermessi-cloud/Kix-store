-- Remove the remaining explicit anon grant on the staff helper RPC.
begin;
revoke execute on function public.is_staff() from anon;
commit;