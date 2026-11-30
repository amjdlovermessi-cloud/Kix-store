from pathlib import Path
from datetime import datetime, timezone
import re
import xml.etree.ElementTree as ET
import sys

site = Path(sys.argv[1]).resolve()
base = "https://kixstore.fluxcast.dev"
pages = {
    "index.html": ("KIX Store | متجر المنتجات الرقمية والألعاب والاشتراكات في العراق", "تسوّق بطاقات الألعاب والاشتراكات والشحن والخدمات الرقمية في KIX Store. أسعار واضحة، طلب سهل، ودعم للزبائن داخل العراق."),
    "about.html": ("من نحن | KIX Store", "تعرف على KIX Store، متجرك للمنتجات الرقمية وبطاقات الألعاب والاشتراكات وخدمات الشحن في العراق."),
    "payment.html": ("طرق الدفع | KIX Store", "تعرف على طرق الدفع المتاحة في KIX Store وخطوات تأكيد التحويل واستلام المنتجات الرقمية."),
    "contact.html": ("تواصل معنا | KIX Store", "تواصل مع دعم KIX Store لمتابعة الطلبات والاستفسار عن المنتجات الرقمية والدفع والتسليم."),
    "faq.html": ("الأسئلة الشائعة | KIX Store", "إجابات عن الشراء والدفع والتسليم والضمان في KIX Store."),
    "guarantee.html": ("الضمان والاسترداد | KIX Store", "اقرأ شروط الضمان والاستبدال والاسترداد للمنتجات الرقمية في KIX Store قبل الشراء."),
    "how-to-order.html": ("كيفية الطلب | KIX Store", "دليل مبسط لشراء المنتجات الرقمية من KIX Store، من اختيار المنتج إلى الدفع واستلام الطلب."),
    "product-detail.html": ("تفاصيل المنتج | KIX Store", "اكتشف تفاصيل المنتجات الرقمية في KIX Store وتحقق من المنصة والمنطقة والسعر قبل الطلب.")
}
def set_meta(html, name, content, attr="name"):
    pattern = re.compile(r'<meta\\s+' + attr + r'=["\\']' + re.escape(name) + r'["\\'][^>]*>', re.I)
    tag = f'<meta {attr}="{name}" content="{content}">'
    if pattern.search(html):
        return pattern.sub(tag, html, count=1)
    return re.sub(r'</head\\s*>', tag + '\\n</head>', html, count=1, flags=re.I)

for filename, (title, description) in pages.items():
    path = site / filename
    if not path.is_file():
        continue
    html = path.read_text(encoding="utf-8")
    html = re.sub(r'<title>.*?</title>', '<title>' + title + '</title>', html, count=1, flags=re.I|re.S) if re.search(r'<title>.*?</title>', html, re.I|re.S) else html.replace('</head>', '<title>' + title + '</title></head>', 1)
    html = set_meta(html, "description", description)
    html = set_meta(html, "robots", "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1")
    canonical = base + ("/" if filename == "index.html" else "/" + filename)
    canonical_tag = f'<link rel="canonical" href="{canonical}">'
    if re.search(r'<link\\s+rel=["\\']canonical["\\']', html, re.I):
        html = re.sub(r'<link\\s+rel=["\\']canonical["\\'][^>]*>', canonical_tag, html, count=1, flags=re.I)
    else:
        html = re.sub(r'</head\\s*>', canonical_tag + '\\n</head>', html, count=1, flags=re.I)
    html = set_meta(html, "og:type", "website", "property")
    html = set_meta(html, "og:site_name", "KIX Store", "property")
    html = set_meta(html, "og:locale", "ar_IQ", "property")
    html = set_meta(html, "og:title", title, "property")
    html = set_meta(html, "og:description", description, "property")
    html = set_meta(html, "og:url", canonical, "property")
    html = set_meta(html, "og:image", base + "/assets/kix-mascot-3d.png", "property")
    html = set_meta(html, "twitter:card", "summary_large_image")
    html = set_meta(html, "twitter:title", title)
    html = set_meta(html, "twitter:description", description)
    html = set_meta(html, "twitter:image", base + "/assets/kix-mascot-3d.png")
    html = re.sub(r'<html\\b(?![^>]*\\blang=)', '<html lang="ar-IQ"', html, count=1, flags=re.I)
    html = html.replace('<html lang="ar"', '<html lang="ar-IQ"', 1)
    if filename == "index.html" and 'id="kixStoreStructuredData"' not in html:
        schema = {
            "@context": "https://schema.org",
            "@type": "Store",
            "name": "KIX Store",
            "url": base + "/",
            "description": description,
            "image": base + "/assets/kix-mascot-3d.png",
            "logo": base + "/assets/kix-symbol.svg",
            "currenciesAccepted": "IQD, USD",
            "areaServed": {"@type": "Country", "name": "Iraq"},
            "availableLanguage": ["Arabic", "English"],
            "sameAs": ["https://www.instagram.com/kixstore_1/", "https://t.me/kixstore1"]
        }
        import json
        script = '<script id="kixStoreStructuredData" type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + '</script>'
        html = re.sub(r'</head\\s*>', script + '\\n</head>', html, count=1, flags=re.I)
    path.write_text(html, encoding="utf-8")

urls = ["index.html", "about.html", "payment.html", "contact.html", "faq.html", "guarantee.html", "how-to-order.html", "product-detail.html"]
today = datetime.now(timezone.utc).date().isoformat()
urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
for filename in urls:
    if not (site / filename).is_file():
        continue
    entry = ET.SubElement(urlset, "url")
    ET.SubElement(entry, "loc").text = base + ("/" if filename == "index.html" else "/" + filename)
    ET.SubElement(entry, "lastmod").text = today
    ET.SubElement(entry, "changefreq").text = "weekly"
    ET.SubElement(entry, "priority").text = "1.0" if filename == "index.html" else "0.6"
ET.indent(urlset, space="  ")
ET.ElementTree(urlset).write(site / "sitemap.xml", encoding="utf-8", xml_declaration=True)
(site / "robots.txt").write_text("User-agent: *\\nAllow: /\\nDisallow: /owner.html\\nDisallow: /admin.js\\nDisallow: /supplier.html\\nSitemap: " + base + "/sitemap.xml\\n", encoding="utf-8")
print("KIX SEO installed: Arabic metadata, canonical URLs, Open Graph, Store structured data, robots.txt, and sitemap.xml.")
