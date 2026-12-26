from pathlib import Path
import os, re, sys
site=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parent.parent
index=site/'index.html'
if not index.is_file(): raise SystemExit('KIX experience upgrade: index.html missing')
for name in ('kix-nexus-store.css','kix-storefront-tools.js'):
 src=root/name
 if not src.is_file(): raise SystemExit(f'Missing KIX experience asset: {src}')
 (site/name).write_bytes(src.read_bytes())
for page in sorted(site.rglob('*.html')):
 html=page.read_text(encoding='utf-8')
 rel=Path(os.path.relpath(site/'kix-nexus-store.css',page.parent)).as_posix()
 tag=f'<link rel="stylesheet" href="{rel}?v=20261226-2">'
 if 'kix-nexus-store.css' in html:
  html=re.sub(r'<link\b[^>]*href=["\'][^"\']*kix-nexus-store\.css[^"\']*["\'][^>]*>',tag,html,count=1,flags=re.I)
 elif re.search(r'</head\s*>',html,re.I):
  html=re.sub(r'</head\s*>',tag+'\n</head>',html,count=1,flags=re.I)
 page.write_text(html,encoding='utf-8')
html=index.read_text(encoding='utf-8')
script='<script src="kix-storefront-tools.js?v=20261226-2" defer></script>'
if 'kix-storefront-tools.js' not in html:
 html=re.sub(r'</head\s*>',script+'\n</head>',html,count=1,flags=re.I)
index.write_text(html,encoding='utf-8')
# Keep the root page as the native vertical scroller. Do not inject literal
# backslash-n sequences: they are invalid CSS tokens, not line breaks.
css_path = site / 'kix-nexus-store.css'
css = css_path.read_text(encoding='utf-8')
css = re.sub(r"(?:\\n|\n)/\* Native mobile scrolling:.*$", "", css, flags=re.S)
css = css.rstrip() + """

/* Native mobile scrolling: let the browser handle the first vertical gesture. */
html {
  overflow-x: hidden !important;
  overflow-y: auto !important;
  touch-action: pan-y pinch-zoom !important;
  overscroll-behavior-y: auto !important;
}
body {
  overflow-x: hidden !important;
  overflow-y: visible !important;
  touch-action: pan-y pinch-zoom !important;
  overscroll-behavior-y: auto !important;
  -webkit-overflow-scrolling: touch !important;
}
"""
css_path.write_text(css, encoding='utf-8')
print('KIX experience upgrade installed with valid native-scroll CSS.')
