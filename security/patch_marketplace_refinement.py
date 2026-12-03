from pathlib import Path
import os
import re
import sys

site = Path(sys.argv[1]).resolve()
index = site / "index.html"
if not index.is_file():
    raise SystemExit("Marketplace refinement: index.html not found")

repo_root = Path(__file__).resolve().parent.parent
stylesheet = repo_root / "kix-marketplace-refinement.css"
palette_source = repo_root / "kix-vibrant-palette.css"
if not stylesheet.is_file():
    raise SystemExit(f"Missing marketplace stylesheet: {stylesheet}")
if not palette_source.is_file():
    raise SystemExit(f"Missing vibrant palette stylesheet: {palette_source}")
(site / "kix-marketplace-refinement.css").write_bytes(stylesheet.read_bytes())
(site / "kix-vibrant-palette.css").write_bytes(palette_source.read_bytes())

html = index.read_text(encoding="utf-8")
html = html.replace(
    '<meta name="description" content="Kix Store، وجهتك للألعاب والاشتراكات والمنتجات الرقمية.">',
    '<meta name="description" content="وجهتك للمنتجات والخدمات الرقمية: ألعاب، اشتراكات مشاهدة، أدوات ذكاء اصطناعي، إنتاجية وتعلّم.">'
)
html = html.replace('<title>Kix Store | Play · Buy · Enjoy</title>', '<title>Kix Store | اكتشف عالمك الرقمي</title>')
html = html.replace(
    '<div class="announcement"><span class="pulse"></span> عالمك الرقمي يبدأ من Kix Store <b>✦</b> ألعاب واشتراكات وبطاقات رقمية</div>',
    '<div class="announcement"><span class="pulse"></span> وجهتك لكل ما هو رقمي <b>✦</b> ألعاب، مشاهدة، ذكاء اصطناعي، إنتاجية وتعلّم</div>'
)
html = html.replace('✦ اختيارات رقمية واضحة وتجربة أسهل', 'اختيارات أكثر. تفاصيل أوضح. تجربة شراء أسهل.')
html = html.replace('منتجات <em>Kix</em>', 'اكتشف ما يناسبك')
html = html.replace('اختَر منتجك وأضفه إلى السلة.', 'من الترفيه إلى أدوات العمل والتعلّم، اكتشف خدماتك الرقمية بمكان واحد.')

board = """<div class="hero-visual marketplace-board" aria-label="مجالات المتجر الرقمية">
        <div class="marketplace-board-head"><span>YOUR DIGITAL WORLD</span><b>01 / 05</b></div>
        <div class="marketplace-board-feature"><div class="marketplace-feature-copy"><small>DISCOVER MORE</small><strong>مساحة واحدة<br>لاحتمالات أكثر</strong><span>اختَر. استمتع. أنجز.</span></div><div class="marketplace-orbit-art marketplace-icons" aria-hidden="true"><span class="marketplace-icon-card">GAME</span><span class="marketplace-icon-card violet">AI</span><span class="marketplace-icon-card mint">PLAY</span></div></div>
      </div>"""
if "marketplace-board" not in html:
    html, count = re.subn(
        r'<div class="hero-visual" aria-hidden="true">[\s\S]*?(?=</section>)',
        board, html, count=1
    )
    if count != 1:
        raise SystemExit("Marketplace refinement: homepage hero visual was not found")

html = re.sub(r'<style>\.kix-instagram-footer\{[\s\S]*?</style>', '', html, count=1)
html = re.sub(r'<style>\.kix-social-footer\{[\s\S]*?</style>', '', html, count=1)

css_tag = '<link rel="stylesheet" href="kix-marketplace-refinement.css?v=20261201-1">'
if "kix-marketplace-refinement.css" not in html:
    html = re.sub(r'</head\s*>', css_tag + "\n</head>", html, count=1, flags=re.I)
index.write_text(html, encoding="utf-8")

# Load the vibrant palette last on every page so it consistently overrides legacy colors.
for page in sorted(site.rglob("*.html")):
    page_html = page.read_text(encoding="utf-8")
    relative = Path(os.path.relpath(site / "kix-vibrant-palette.css", page.parent)).as_posix()
    tag = f'<link rel="stylesheet" href="{relative}?v=20261201-1">'
    if "kix-vibrant-palette.css" in page_html:
        page_html = re.sub(
            r'<link\b[^>]*href=["\'][^"\']*kix-vibrant-palette\.css[^"\']*["\'][^>]*>',
            tag, page_html, count=1, flags=re.I
        )
    else:
        if not re.search(r'</head\s*>', page_html, flags=re.I):
            print(f"Skipping HTML verification fragment without a head: {page.relative_to(site)}")
            continue
        page_html = re.sub(r'</head\s*>', tag + "\n</head>", page_html, count=1, flags=re.I)
    page.write_text(page_html, encoding="utf-8")

print("Marketplace refinement and vibrant palette installed across all storefront and admin pages.")
