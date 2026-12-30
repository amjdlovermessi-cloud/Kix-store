from pathlib import Path
import re
import sys

site = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
owner = site / "owner.html"
if not owner.is_file():
    raise SystemExit("Password recovery patch: owner.html not found")

asset = Path(__file__).resolve().parent.parent / "kix-password-recovery.js"
if not asset.is_file():
    raise SystemExit("Password recovery patch: kix-password-recovery.js not found")
(site / asset.name).write_bytes(asset.read_bytes())

html = owner.read_text(encoding="utf-8")
tag = '<script src="kix-password-recovery.js?v=20261230-1" defer></script>'
if "kix-password-recovery.js" not in html:
    match = re.search(r"</body\\s*>", html, flags=re.I)
    if not match:
        raise SystemExit("Password recovery patch: owner.html has no closing body tag")
    html = html[:match.start()] + tag + "\\n" + html[match.start():]
owner.write_text(html, encoding="utf-8")
print("KIX owner password recovery UI installed.")
