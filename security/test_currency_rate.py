from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent.parent
currency = (root / "kix-currency.js").read_text(encoding="utf-8")
assert "let IQD_PER_USD = 1552;" in currency
assert ".eq('key', 'usd_iqd_rate').maybeSingle()" in currency
assert "IQD_PER_USD = rate" in currency
assert "formatUSD(amount)" in currency and "IQD_PER_USD.toLocaleString" in currency
migration = (root / "supabase/migrations/20261228170000_kix_rls_and_transfer_hardening.sql").read_text(encoding="utf-8")
assert "('usd_iqd_rate', '1552')" in migration
subprocess.run(["node", "--check", str(root / "kix-currency.js")], check=True, capture_output=True, text=True)

with tempfile.TemporaryDirectory(prefix="kix-currency-settings-") as tmp:
    site = Path(tmp)
    for name in ("kix-public-features.js", "kix-public-features.css", "kix-admin-reviews.js", "kix-currency.js", "kix-currency.css"):
        shutil.copy2(root / name, site / name)
    shutil.copy2(root / "security/patch_public_features.py", site / "patch_public_features.py")
    (site / "index.html").write_text("<html><head></head><body></body></html>", encoding="utf-8")
    (site / "owner.html").write_text('<html><body><form id="settingsForm" class="settings-form"><button>حفظ الإعدادات</button></form></body></html>', encoding="utf-8")
    patch = site / "patch_public_features.py"
    subprocess.run([sys.executable, str(patch), str(site)], check=True, capture_output=True, text=True)
    owner = (site / "owner.html").read_text(encoding="utf-8")
    assert 'name="usd_iqd_rate"' in owner
    assert owner.count('name="usd_iqd_rate"') == 1
    subprocess.run([sys.executable, str(patch), str(site)], check=True, capture_output=True, text=True)
    owner = (site / "owner.html").read_text(encoding="utf-8")
    assert owner.count('name="usd_iqd_rate"') == 1
print("KIX owner-editable currency rate regression test passed.")
