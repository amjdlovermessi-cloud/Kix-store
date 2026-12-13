from pathlib import Path
import re, shutil
root = Path(__file__).resolve().parent.parent
site = Path(__import__('sys').argv[1])
for name in ('kix-7le-redesign.css','kix-7le-redesign.js'):
    shutil.copy2(root / name, site / name)
for page in site.rglob('*.html'):
    try: html = page.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError): continue
    rel_css = 'kix-7le-redesign.css'
    rel_js = 'kix-7le-redesign.js'
    prefix = '' if page.parent == site else '../' * len(page.relative_to(site).parent.parts)
    css_tag = f'<link rel="stylesheet" href="{prefix}{rel_css}?v=1">'
    js_tag = f'<script defer src="{prefix}{rel_js}?v=1"></script>'
    if rel_css not in html and '</head>' in html:
        html = html.replace('</head>', css_tag + '\\n</head>', 1)
    if page.name == 'index.html' and rel_js not in html and '</body>' in html:
        html = html.replace('</body>', js_tag + '\\n</body>', 1)
    page.write_text(html, encoding='utf-8')
print('KIX 7LE-inspired visual refresh injected.')
