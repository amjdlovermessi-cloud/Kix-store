from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-support-") as tmp:
    base = Path(tmp)
    (base / "security").mkdir()
    shutil.copy2(root / "security/patch_customer_support.py", base / "security/patch_customer_support.py")
    for name in ("kix-customer-support.js", "kix-customer-support.css"):
        shutil.copy2(root / name, base / name)

    site = base / "site"
    (site / "pages").mkdir(parents=True)
    (site / "index.html").write_text("<html><head></head><body><main>Store</main></body></html>", encoding="utf-8")
    (site / "pages" / "contact.html").write_text("<html><head></head><body>Contact</body></html>", encoding="utf-8")
    (site / "owner.html").write_text("<html><head></head><body>Owner</body></html>", encoding="utf-8")
    (site / "admin").mkdir()
    (site / "admin" / "index.html").write_text("<html><head></head><body>Admin</body></html>", encoding="utf-8")

    command = [sys.executable, str(base / "security/patch_customer_support.py"), str(site)]
    subprocess.run(command, check=True, capture_output=True, text=True)

    home = (site / "index.html").read_text(encoding="utf-8")
    contact = (site / "pages" / "contact.html").read_text(encoding="utf-8")
    assert 'kix-customer-support.css?v=20261202-1' in home
    assert 'kix-customer-support.js?v=20261202-1' in home
    assert '../kix-customer-support.css?v=20261202-1' in contact
    assert '../kix-customer-support.js?v=20261202-1' in contact
    assert 'kix-customer-support.js' not in (site / "owner.html").read_text(encoding="utf-8")
    assert 'kix-customer-support.js' not in (site / "admin" / "index.html").read_text(encoding="utf-8")
    subprocess.run(["node", "--check", str(site / "kix-customer-support.js")], check=True)
    before = home
    subprocess.run(command, check=True, capture_output=True, text=True)
    assert (site / "index.html").read_text(encoding="utf-8") == before

print("KIX customer support widget regression test passed.")
