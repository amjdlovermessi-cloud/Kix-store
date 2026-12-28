create or replace function public.reserve_coupon(p_code text, p_subtotal_iqd bigint)
returns jsonb language plpgsql security invoker set search_path = ''
as $$
declare c public.coupons%rowtype; v_discount bigint;
begin
  select * into c from public.coupons
  where code = upper(trim(p_code)) and active = true
    and (starts_at is null or starts_at <= now())
    and (expires_at is null or expires_at > now())
    and p_subtotal_iqd >= min_order_iqd
    and (usage_limit is null or usage_count < usage_limit)
  for update;
  if not found then return jsonb_build_object('valid', false, 'message', 'كود الخصم غير صالح أو منتهي أو وصل حد الاستخدام.'); end if;
  if c.discount_type = 'percent' then v_discount := floor(p_subtotal_iqd * c.discount_value / 100.0)::bigint;
  else v_discount := c.discount_value; end if;
  if c.max_discount_iqd is not null then v_discount := least(v_discount, c.max_discount_iqd); end if;
  v_discount := least(greatest(v_discount, 0), p_subtotal_iqd);
  update public.coupons set usage_count = usage_count + 1, updated_at = now() where id = c.id;
  return jsonb_build_object('valid', true, 'code', c.code, 'discount_iqd', v_discount,
    'subtotal_iqd', p_subtotal_iqd, 'total_iqd', greatest(p_subtotal_iqd - v_discount, 0));
end;
$$;
create or replace function public.release_coupon(p_code text)
returns void language sql security invoker set search_path = ''
as $$
  update public.coupons set usage_count = greatest(usage_count - 1, 0), updated_at = now()
  where code = upper(trim(p_code));
$$;
revoke all on function public.reserve_coupon(text,bigint) from public, anon, authenticated;
revoke all on function public.release_coupon(text) from public, anon, authenticated;
grant execute on function public.reserve_coupon(text,bigint) to service_role;
grant execute on function public.release_coupon(text) to service_role;
