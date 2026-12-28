from pathlib import Path

root = Path(__file__).resolve().parent.parent
order = (root / "supabase/functions/create-order/index.ts").read_text(encoding="utf-8")
visit = (root / "supabase/functions/track-store-visit/index.ts").read_text(encoding="utf-8")
notify = (root / "supabase/functions/kix-telegram-admin/index.ts").read_text(encoding="utf-8")
migration = (root / "supabase/migrations/20261201165618_security_context_hardening_20261201.sql").read_text(encoding="utf-8")
staff = (root / "supabase/migrations/20261127172801_store_staff_permissions.sql").read_text(encoding="utf-8")

assert "reserve_coupon" in order and "release_coupon" in order
assert "coupon_code: couponCode || null" in order
assert "discount_iqd: discount" in order and "total_iqd: finalTotal" in order
assert "p_subtotal_iqd: total" in order
assert "reservedCoupon = null" in order
assert "p_max_requests:30" in visit and "p_window_seconds:600" in visit
assert "if(rateError)" in visit and "allowed!==true" in visit
assert "rawIp+'|track-store-visit'" in visit
assert "hmacSha256Hex(serviceRoleKey" in order
assert "'x-kix-timestamp': notificationTimestamp" in order
assert "'x-kix-signature': `sha256=${notificationSignature}`" in order
assert "verify_order_notification_signature" in notify
assert "const notifyController = new AbortController()" in order
assert "setTimeout(() => notifyController.abort(), 4000)" in order
assert "signal: notifyController.signal" in order
assert "clearTimeout(notifyTimeout)" in order
assert "crypto.subtle.sign('HMAC'" in notify
assert "security invoker" in migration.lower()
assert "session_user in ('postgres', 'supabase_admin')" in migration
assert "current_user in" not in migration
guard = migration.split("create or replace function public.guard_profile_role()", 1)[1].split("drop trigger if exists guard_profile_role", 1)[0]
assert "security invoker" in guard.lower()
assert "security definer" not in guard.lower()
assert 'drop policy if exists "staff view payment receipts"' in migration
assert "as $$" in staff and "as $\n" not in staff
print("Coupon checkout, visit throttling, and corrected security migration checks passed.")

owner_grants = (root / "supabase/migrations/20261201170336_restrict_anon_owner_staff_helpers_20261201.sql").read_text(encoding="utf-8")
staff_anon_revoke = (root / "supabase/migrations/20261201170354_revoke_anon_is_staff_20261201.sql").read_text(encoding="utf-8")
assert "revoke execute on function public.is_owner() from public" in owner_grants
assert "revoke execute on function public.is_staff() from public" in owner_grants
assert "revoke execute on function public.is_staff() from anon" in staff_anon_revoke
