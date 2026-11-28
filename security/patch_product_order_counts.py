from pathlib import Path
import re
import sys

site = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parent.parent
for name in ("kix-product-order-counts.js", "kix-product-order-counts.css"):
    source = root / name
    if not source.is_file():
        raise SystemExit(f"Missing product statistics asset: {source}")
    (site / name).write_bytes(source.read_bytes())

index = site / "index.html"
html = index.read_text(encoding="utf-8")
if 'id="kixPublicStats"' not in html:
    raise SystemExit("Public statistics section not found in index.html")
if "kix-product-order-counts.css" not in html:
    html = re.sub(r"</head\\s*>", '<link rel="stylesheet" href="kix-product-order-counts.css?v=20261128-1">\\n</head>', html, count=1, flags=re.I)
if "kix-product-order-counts.js" not in html:
    html = re.sub(r"</head\\s*>", '<script src="kix-product-order-counts.js?v=20261128-1" defer></script>\\n</head>', html, count=1, flags=re.I)
if "kix-product-order-counts.js" not in html or "kix-product-order-counts.css" not in html:
    raise SystemExit("Could not install product statistics assets")
index.write_text(html, encoding="utf-8")
print("Product availability, purchase totals, and per-product order counts installed.")
