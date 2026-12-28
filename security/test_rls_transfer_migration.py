from pathlib import Path
root = Path(__file__).resolve().parent.parent
sql = (root / "supabase/migrations/20261228170000_kix_rls_and_transfer_hardening.sql").read_text(encoding="utf-8")
assert "public.is_service_context()" in sql
assert "request.jwt.claim.role" not in sql
assert "asiacell_card" in sql
assert "payment_transactions_method_check" in sql
assert "on delete restrict" in sql
assert "products_category_id_fkey" in sql
assert 'authenticated read permitted orders' in sql
assert 'authenticated read permitted order items' in sql
assert 'drop policy if exists "owners read payment transactions"' in sql
assert 'owner insert payment settings' in sql
assert 'owner update payment settings' in sql
assert 'owner delete payment settings' in sql
assert "revoke all on function public.transfer_store_ownership(uuid, uuid) from public, anon, authenticated" in sql
assert "grant execute on function public.transfer_store_ownership(uuid, uuid) to service_role" in sql
for policy, condition in (
    ('public read active categories', 'to anon using (active = true)'),
    ('public read active products', 'to anon using (active = true)'),
    ('public read approved store reviews', 'to anon using (approved = true)'),
    ('public read active store content', 'to anon using (active = true)'),
):
    fragment = sql.split(f'create policy "{policy}"', 1)[1].split(';', 1)[0]
    assert condition in fragment
    assert "is_staff()" not in fragment
assert 'drop policy if exists "staff manage categories"' in sql
assert all(f'create policy "{name}"' in sql for name in (
    'staff insert categories', 'staff update categories', 'staff delete categories',
    'owner insert store content', 'owner update store content', 'owner delete store content'
))
assert "begin;" in sql.lower() and "commit;" in sql.lower()
print("KIX RLS and owner-transfer migration regression test passed.")
