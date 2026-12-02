-- Transfer the single store owner atomically after both email OTPs are verified by the Edge Function.
create or replace function public.transfer_store_ownership(p_old_owner_id uuid, p_new_owner_id uuid)
returns void
language plpgsql
security invoker
set search_path = public
as $$
declare
  v_role text;
  v_rows integer;
begin
  if current_setting('request.jwt.claim.role', true) <> 'service_role' then
    raise exception 'عملية نقل الملكية تتطلب صلاحية خادم موثوقة.';
  end if;
  if p_old_owner_id is null or p_new_owner_id is null or p_old_owner_id = p_new_owner_id then
    raise exception 'بيانات نقل الملكية غير صحيحة.';
  end if;

  update public.profiles
     set role = 'manager'
   where id = p_old_owner_id and role = 'owner';
  get diagnostics v_rows = row_count;
  if v_rows <> 1 then
    raise exception 'المالك الحالي لم يعد مالكاً لهذا المتجر.';
  end if;

  update public.profiles
     set role = 'owner'
   where id = p_new_owner_id and role in ('customer', 'manager');
  get diagnostics v_rows = row_count;
  if v_rows <> 1 then
    raise exception 'الحساب الجديد غير موجود أو لا يمكن تعيينه مالكاً.';
  end if;
end;
$$;

revoke all on function public.transfer_store_ownership(uuid, uuid) from public, anon, authenticated;
grant execute on function public.transfer_store_ownership(uuid, uuid) to service_role;
