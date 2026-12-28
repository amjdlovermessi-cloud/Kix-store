from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parent.parent
archive = root / "Kix-Store-Ready-to-Upload.zip"
if not archive.is_file():
    raise SystemExit("Store source archive is missing")

with tempfile.TemporaryDirectory(prefix="kix-checkout-test-") as tmp:
    site = Path(tmp)
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(site)
    import re
    original_store = (site / "store.js").read_text(encoding="utf-8")
    print("DEBUG_SOURCE_ARCHIVE_LOADED")
    for match in re.finditer("payment_method", original_store):
        snippet = original_store[max(0, match.start()-180):match.start()+260]
        snippet = re.sub(r"\\d{8,}", "[NUMBER]", snippet)
        print("CHECKOUT PAYMENT PAYLOAD CONTEXT:", snippet)
    subprocess.run([sys.executable, str(root / "security/patch_payment_experience.py"), str(site)], check=True)
    store = (site / "store.js").read_text(encoding="utf-8")
    assert "e.target.reset()" in store, "Checkout reset must use the persistent event target"
    assert "e.currentTarget.reset()" not in store, "Stale currentTarget reset remains"
    assert "receipt_data:f.get('receipt_data')" in store, "Receipt payload was not added"
print("Extracted checkout archive patch checks passed.")
