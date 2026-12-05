from pathlib import Path
import os,re,sys
site=Path(sys.argv[1]).resolve(); root=Path(__file__).resolve().parent.parent
for n in ("kix-owner-content.js","kix-owner-content.css","kix-store-content.js","kix-store-content.css"):
 (site/n).write_bytes((root/n).read_bytes())
for page in site.rglob("*.html"):
 h=page.read_text(encoding="utf-8")
 for n in ("kix-owner-content.css","kix-store-content.css"):
  rel=Path(os.path.relpath(site/n,page.parent)).as_posix()
  if n not in h: h=re.sub(r"</head\s*>",f'<link rel="stylesheet" href="{rel}?v=20261205-1">\n</head>',h,count=1,flags=re.I)
 if page.name=="index.html" and "kix-store-content.js" not in h: h=re.sub(r"</body\s*>",'<script src="kix-store-content.js?v=20261205-1" defer></script>\n</body>',h,count=1,flags=re.I)
 if page.name=="owner.html" and "kix-owner-content.js" not in h: h=re.sub(r"</body\s*>",'<script src="kix-owner-content.js?v=20261205-1" defer></script>\n</body>',h,count=1,flags=re.I)
 page.write_text(h,encoding="utf-8")
print("KIX owner content tools installed")
