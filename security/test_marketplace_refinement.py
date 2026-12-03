from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent.parent
patch = root / "security" / "patch_marketplace_refinement.py"
palette = root / "kix-vibrant-palette.css"
with tempfile.TemporaryDirectory(prefix="kix-market-test-") as tmp:
    site = Path(tmp)
    nested = site / "owner" / "orders"
    nested.mkdir(parents=True)
    (site / "index.html").write_text("""<!doctype html><html><head><meta name="description" content="Kix Store، وجهتك للألعاب والاشتراكات والمنتجات الرقمية."><title>Kix Store | Play · Buy · Enjoy</title></head><body><div class="announcement"><span class="pulse"></span> عالمك الرقمي يبدأ من Kix Store <b>✦</b> ألعاب واشتراكات وبطاقات رقمية</div><section class="hero wrap"><div class="hero-copy"><h1>كل عالمك الرقمي</h1><div class="hero-note">✦ اختيارات رقمية واضحة وتجربة أسهل</div></div><div class="hero-visual" aria-hidden="true"><div class="hero-mark"><img src="assets/kix-symbol.svg"></div></div></section><h2>منتجات <em>Kix</em></h2><p>اختَر منتجك وأضفه إلى السلة.</p><section class="kix-instagram-footer"><style>.kix-instagram-footer{color:red}</style></section><section class="kix-social-footer"><style>.kix-social-footer{color:red}</style></section></body></html>""", encoding="utf-8")
    (nested / "index.html").write_text("<html><head><title>Admin</title></head><body></body></html>", encoding="utf-8")
    (site / "google-verification.html").write_text("google-site-verification: token", encoding="utf-8")
    subprocess.run([sys.executable, str(patch), str(site)], check=True, capture_output=True, text=True)
    html = (site / "index.html").read_text(encoding="utf-8")
    admin = (nested / "index.html").read_text(encoding="utf-8")
    assert "marketplace-board" in html
    assert "marketplace-icons" in html
    assert "mascot-art" not in html
    assert "kix-mascot-3d.png" not in html
    assert "kix-marketplace-refinement.css?v=20261201-1" in html
    assert "kix-vibrant-palette.css?v=20261201-1" in html
    assert "وجهتك لكل ما هو رقمي" in html
    assert "اكتشف ما يناسبك" in html
    assert "rgba(255,55,75" not in html
    assert 'href="../../kix-vibrant-palette.css?v=20261201-1"' in admin
    assert (site / "kix-vibrant-palette.css").read_text(encoding="utf-8") == palette.read_text(encoding="utf-8")
    before_home, before_admin = html, admin
    subprocess.run([sys.executable, str(patch), str(site)], check=True, capture_output=True, text=True)
    assert (site / "index.html").read_text(encoding="utf-8") == before_home
    assert (nested / "index.html").read_text(encoding="utf-8") == before_admin
print("Marketplace and vibrant palette regression test passed.")
