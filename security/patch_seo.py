from pathlib import Path
from datetime import datetime, timezone
import json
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

def set_meta(html, key, value, attr="name"):
    pattern = re.compile(r'<meta[^>]*' + attr + r'="' + re.escape(key) + r'"[^>]*>', re.I)
    tag = '<meta ' + attr + '="' + key + '" content="' + value + '">'
    if pattern.search(html):
        return pattern.sub(lambda _: tag, html, count=1)
    return re.sub(r'</head\s*>', lambda _: tag + "\n</head>", html, count=1, flags=re.I)

for filename, (title, description) in pages.items():
    path = site / filename
    if not path.is_file():
        continue
    html = path.read_text(encoding="utf-8")
    title_tag = "<title>" + title + "</title>"
    if re.search(r'<title>.*?</title>', html, re.I | re.S):
        html = re.sub(r'<title>.*?</title>', lambda _: title_tag, html, count=1, flags=re.I | re.S)
    else:
        html = re.sub(r'</head\s*>', lambda _: title_tag + "\n</head>", html, count=1, flags=re.I)

    html = set_meta(html, "description", description)
    if filename == "product-detail.html":
        html = html.replace('src="kix-product-detail.js"', 'src="kix-product-detail.js?v=20261130-1"')
    html = set_meta(html, "robots", "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1")
    canonical = base + ("/" if filename == "index.html" else "/" + filename)
    canonical_tag = '<link rel="canonical" href="' + canonical + '">'
    if re.search(r'<link[^>]*rel="canonical"', html, re.I):
        html = re.sub(r'<link[^>]*rel="canonical"[^>]*>', lambda _: canonical_tag, html, count=1, flags=re.I)
    else:
        html = re.sub(r'</head\s*>', lambda _: canonical_tag + "\n</head>", html, count=1, flags=re.I)

    for key, value in (
        ("og:type", "website"), ("og:site_name", "KIX Store"),
        ("og:locale", "ar_IQ"), ("og:title", title),
        ("og:description", description), ("og:url", canonical),
        ("og:image", base + "/assets/kix-mascot-3d.png")
    ):
        html = set_meta(html, key, value, "property")
    for key, value in (
        ("twitter:card", "summary_large_image"), ("twitter:title", title),
        ("twitter:description", description),
        ("twitter:image", base + "/assets/kix-mascot-3d.png")
    ):
        html = set_meta(html, key, value)

    html = re.sub(r'<html\b(?![^>]*\blang=)', '<html lang="ar-IQ"', html, count=1, flags=re.I)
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
        script = '<script id="kixStoreStructuredData" type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + '</script>'
        html = re.sub(r'</head\s*>', lambda _: script + "\n</head>", html, count=1, flags=re.I)

    path.write_text(html, encoding="utf-8")

urls = ["index.html", "about.html", "payment.html", "contact.html", "faq.html", "guarantee.html", "how-to-order.html"]
today = datetime.now(timezone.utc).date().isoformat()
urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")

def add_url(loc, priority):
    entry = ET.SubElement(urlset, "url")
    ET.SubElement(entry, "loc").text = loc
    ET.SubElement(entry, "lastmod").text = today
    ET.SubElement(entry, "changefreq").text = "weekly"
    ET.SubElement(entry, "priority").text = priority

for filename in urls:
    if (site / filename).is_file():
        add_url(base + ("/" if filename == "index.html" else "/" + filename), "1.0" if filename == "index.html" else "0.6")

try:
    config = (site / "config.js").read_text(encoding="utf-8")
    url_match = re.search(r"supabaseUrl:\s*['\"]([^'\"]+)", config)
    key_match = re.search(r"supabaseAnonKey:\s*['\"]([^'\"]+)", config)
    if url_match and key_match:
        from urllib.request import Request, urlopen
        api_url = url_match.group(1).rstrip("/") + "/rest/v1/products?select=id&active=eq.true&order=sort_order.asc&limit=1000"
        request = Request(api_url, headers={"apikey": key_match.group(1), "Authorization": "Bearer " + key_match.group(1), "Accept": "application/json"})
        with urlopen(request, timeout=20) as response:
            products = json.loads(response.read().decode("utf-8"))
        for product in products:
            product_id = product.get("id")
            if product_id is not None:
                add_url(base + "/product-detail.html?id=" + __import__("urllib.parse", fromlist=["quote"]).quote(str(product_id), safe=""), "0.7")
        print("Sitemap includes " + str(len(products)) + " active product URLs.")
    else:
        print("SEO warning: Supabase public config not found; product URLs were not added.")
except Exception as exc:
    print("SEO warning: could not fetch product IDs for sitemap: " + str(exc))

ET.indent(urlset, space="  ")
ET.ElementTree(urlset).write(site / "sitemap.xml", encoding="utf-8", xml_declaration=True)
(site / "robots.txt").write_text(
    "User-agent: *\nAllow: /\nDisallow: /owner.html\nDisallow: /admin.js\nDisallow: /supplier.html\nSitemap: " + base + "/sitemap.xml\n",
    encoding="utf-8"
)
print("KIX SEO installed: Arabic metadata, canonical URLs, Open Graph, Store structured data, robots.txt, and sitemap.xml.")
