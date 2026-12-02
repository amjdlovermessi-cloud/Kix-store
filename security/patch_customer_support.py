from pathlib import Path
import os
import re
import sys

site = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parent.parent

for name in ("kix-customer-support.js", "kix-customer-support.css"):
    source = root / name
    if not source.is_file():
        raise SystemExit(f"Missing customer support asset: {source}")
    (site / name).write_bytes(source.read_bytes())

injected = 0
for page in sorted(site.rglob("*.html")):
    rel_parts = {part.lower() for part in page.relative_to(site).parts}
    if page.name.lower() in {"owner.html", "admin.html", "login.html"} or "admin" in rel_parts:
        continue
    html = page.read_text(encoding="utf-8")
    css_rel = Path(os.path.relpath(site / "kix-customer-support.css", page.parent)).as_posix()
    js_rel = Path(os.path.relpath(site / "kix-customer-support.js", page.parent)).as_posix()
    css_tag = f'<link rel="stylesheet" href="{css_rel}?v=20261202-1">'
    js_tag = f'<script src="{js_rel}?v=20261202-1" defer></script>'

    if "kix-customer-support.css" not in html:
        html = re.sub(r"</head\\s*>", css_tag + "\\n</head>", html, count=1, flags=re.I)
    if "kix-customer-support.js" not in html:
        if re.search(r"</body\\s*>", html, re.I):
            html = re.sub(r"</body\\s*>", js_tag + "\\n</body>", html, count=1, flags=re.I)
        else:
            html += js_tag
    page.write_text(html, encoding="utf-8")
    if "kix-customer-support.js" in html and "kix-customer-support.css" in html:
        injected += 1

if injected == 0:
    raise SystemExit("Customer support widget was not injected into any storefront HTML page")
print(f"KIX customer support widget installed on {injected} public HTML pages.")
