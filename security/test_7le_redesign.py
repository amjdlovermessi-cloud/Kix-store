from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
PATCH = ROOT / "security" / "patch_7le_redesign.py"

with tempfile.TemporaryDirectory() as tmp:
    site = Path(tmp) / "site"
    nested = site / "account"
    nested.mkdir(parents=True)
    (site / "index.html").write_text(
        "<!doctype html><html><head><title>KIX</title></head>"
        "<body><main id='products'>Products</main></body></html>",
        encoding="utf-8",
    )
    (nested / "owner.html").write_text(
        "<!doctype html><html><head></head><body>Owner</body></html>",
        encoding="utf-8",
    )
    (site / "asset.bin").write_bytes(b"\\xff\\xfe")

    subprocess.run([sys.executable, str(PATCH), str(site)], check=True)

    assert (site / "kix-7le-redesign.css").read_bytes() == (ROOT / "kix-7le-redesign.css").read_bytes()
    assert (site / "kix-7le-redesign.js").read_bytes() == (ROOT / "kix-7le-redesign.js").read_bytes()

    index = (site / "index.html").read_text(encoding="utf-8")
    owner = (nested / "owner.html").read_text(encoding="utf-8")
    assert index.count("kix-7le-redesign.css?v=1") == 1
    assert index.count("kix-7le-redesign.js?v=1") == 1
    assert "../kix-7le-redesign.css?v=1" in owner
    assert "kix-7le-redesign.js" not in owner

    subprocess.run([sys.executable, str(PATCH), str(site)], check=True)
    index = (site / "index.html").read_text(encoding="utf-8")
    assert index.count("kix-7le-redesign.css?v=1") == 1
    assert index.count("kix-7le-redesign.js?v=1") == 1

print("7LE-inspired redesign patch tests passed.")
