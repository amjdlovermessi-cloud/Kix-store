from pathlib import Path
import subprocess
root = Path(__file__).resolve().parent.parent
currency = (root / "kix-currency.js").read_text(encoding="utf-8")
assert "let IQD_PER_USD = 1552;" in currency
assert ".eq('key', 'usd_iqd_rate').maybeSingle()" in currency
assert "IQD_PER_USD = rate" in currency
assert "formatUSD(amount)" in currency and "IQD_PER_USD.toLocaleString" in currency
patch = (root / "security/patch_public_features.py").read_text(encoding="utf-8")
assert 'name="usd_iqd_rate"' in patch
migration = (root / "supabase/migrations/20261228170000_kix_rls_and_transfer_hardening.sql").read_text(encoding="utf-8")
assert "('usd_iqd_rate', '1552')" in migration
subprocess.run(["node", "--check", str(root / "kix-currency.js")], check=True, capture_output=True, text=True)
print("KIX owner-editable currency rate regression test passed.")
