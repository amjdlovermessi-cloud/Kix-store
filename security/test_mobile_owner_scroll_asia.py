from pathlib import Path
import subprocess, sys, tempfile

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix='kix-mobile-owner-test-') as tmp:
    site = Path(tmp) / 'site'
    site.mkdir()
    (site / 'index.html').write_text('''<html><head></head><body><div class="head-actions"><a class="owner-link" href="owner.html">لوحة المالك</a></div><script id="kix-owner-shortcut-gate">old gate</script></body></html>''', encoding='utf-8')
    (site / 'kix-nexus-store.css').write_text('html{overflow-y:auto} body{overflow-x:hidden;overflow-y:visible}', encoding='utf-8')
    (site / 'kix-payment-experience.css').write_text('.kix-payment-brand.asia{background:#ed1c2e}', encoding='utf-8')
    subprocess.run([sys.executable, str(root / 'patch_mobile_owner_scroll_asia.py'), str(site)], check=True)
    html = (site / 'index.html').read_text(encoding='utf-8')
    scroll = (site / 'kix-nexus-store.css').read_text(encoding='utf-8')

    assert 'link.hidden=false' in html and 'removeAttribute(\'aria-hidden\')' in html
    assert 'height: auto !important;' in scroll\n    assert '.head-actions .owner-link' in scroll and 'display: inline-flex !important;' in scroll
    assert 'overflow-x: clip !important;' in scroll and 'overflow-y: visible !important;' in scroll
    assert 'overflow-x: hidden !important;' not in scroll
    assert 'filter: brightness(0) invert(1) !important;' in html and 'background: transparent !important;' in html
    assert 'kix-asia-logo-final' in html
    subprocess.run([sys.executable, str(root / 'patch_mobile_owner_scroll_asia.py'), str(site)], check=True)
    assert html == (site / 'index.html').read_text(encoding='utf-8')
print('KIX mobile/owner/Asiacell regression tests passed.')
