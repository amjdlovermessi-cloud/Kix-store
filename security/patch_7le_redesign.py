from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parent.parent
site = Path(sys.argv[1])
for name in ("kix-7le-redesign.css", "kix-7le-redesign.js", "kix-identity-system.css"):
    shutil.copy2(root / name, site / name)

for page in site.rglob("*.html"):
    try:
        html = page.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    prefix = "" if page.parent == site else "../" * len(page.relative_to(site).parent.parts)
    css_tag = f'<link rel="stylesheet" href="{prefix}kix-7le-redesign.css?v=6">'
    js_tag = f'<script defer src="{prefix}kix-7le-redesign.js?v=3"></script>'
    if "kix-7le-redesign.css" not in html and "</head>" in html:
        html = html.replace("</head>", css_tag + "\n</head>", 1)
    elif "kix-7le-redesign.css?v=1" in html:
        html = html.replace("kix-7le-redesign.css?v=1", "kix-7le-redesign.css?v=5")
    if page.name == "index.html":
        identity_tag = '<link rel="stylesheet" href="kix-identity-system.css?v=1">'
        if "kix-identity-system.css" not in html and "</head>" in html:
            html = html.replace("</head>", identity_tag + "\\n</head>", 1)
        elif "kix-identity-system.css" in html:
            import re
            html = re.sub(r'<link\\b[^>]*href=["\\'][^"\\']*kix-identity-system\\.css[^"\\']*["\\'][^>]*>', identity_tag, html, count=1, flags=re.I)
    if page.name == "index.html" and "kix-7le-redesign.js" not in html and "</body>" in html:
        html = html.replace("</body>", js_tag + "\n</body>", 1)
    elif page.name == "index.html" and "kix-7le-redesign.js?v=1" in html:
        html = html.replace("kix-7le-redesign.js?v=1", "kix-7le-redesign.js?v=3")
    page.write_text(html, encoding="utf-8")

print("KIX visual refresh v2 injected.")
