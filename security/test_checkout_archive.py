from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parent.parent
assert "patch_payment_experience.py" in Path(__file__).read_text(encoding="utf-8")
archive = root / "Kix-Store-Ready-to-Upload.zip"
if not archive.is_file():
    raise SystemExit("Store source archive is missing")

with tempfile.TemporaryDirectory(prefix="kix-checkout-test-") as tmp:
    site = Path(tmp)
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(site)
    subprocess.run([sys.executable, str(root / "security/patch_checkout.py"), str(site)], check=True)
    subprocess.run([sys.executable, str(root / "security/patch_payment_experience.py"), str(site)], check=True)
    subprocess.run([sys.executable, str(root / "security/patch_category_sync.py"), str(site)], check=True)
    store = (site / "store.js").read_text(encoding="utf-8")
    assert "e.target.reset()" in store, "Checkout reset must use the persistent event target"
    assert "e.currentTarget.reset()" not in store, "Stale currentTarget reset remains"
    assert "fallbackProducts" not in store, "Static fallback catalog must not be shipped"
    assert "kixCatalogError" in store, "Catalog failure must show retry state"
    admin = (site / "admin.js").read_text(encoding="utf-8")
    assert "select('id',{count:'exact',head:true})" in admin, "Category delete guard was not injected into the real admin source"
    assert "لا يمكن حذف قسم يحتوي على منتجات" in admin
    assert "receipt_data:f.get('receipt_data')" in store, "Receipt payload was not added"
print("Extracted checkout archive patch checks passed.")
