from pathlib import Path
import re
import sys

site = Path(sys.argv[1] if len(sys.argv) > 1 else 'site')
index = site / 'index.html'
if not index.is_file():
    raise SystemExit('KIX mobile/owner patch: index.html not found')

html = index.read_text(encoding='utf-8')
script = r'''<script id="kix-owner-shortcut-gate">
(()=>{const link=document.querySelector('.head-actions .owner-link');if(!link)return;link.hidden=false;link.removeAttribute('aria-hidden');})();
</script>'''
gate_pattern = r'<script[^>]*kix-owner-shortcut-gate[^>]*>[\s\S]*?</script>'
if re.search(gate_pattern, html, flags=re.I):
    html = re.sub(gate_pattern, lambda _: script, html, count=1, flags=re.I)
else:
    if '</body>' not in html:
        raise SystemExit('KIX mobile/owner patch: body closing tag not found')
    html = html.replace('</body>', script + '\n</body>', 1)
index.write_text(html, encoding='utf-8')

css = site / 'kix-nexus-store.css'
if not css.is_file():
    raise SystemExit('KIX mobile/owner patch: kix-nexus-store.css missing')
source = css.read_text(encoding='utf-8')
source = re.sub(r'/\* KIX native scroll root v2 \*/[\s\S]*$', '', source).rstrip()
source += '''

/* KIX native scroll root v2: one vertical scroller on mobile browsers. */
html {
  height: auto !important;
  min-height: 100% !important;
  overflow-x: clip !important;
  overflow-y: auto !important;
  overscroll-behavior-y: auto !important;
  touch-action: pan-y pinch-zoom !important;
  -webkit-overflow-scrolling: touch !important;
}
body {
  height: auto !important;
  min-height: 100vh !important;
  overflow-x: clip !important;
  overflow-y: visible !important;
  overscroll-behavior-y: auto !important;
  touch-action: pan-y pinch-zoom !important;
  -webkit-overflow-scrolling: touch !important;
}
'''
source += """

/* Owner dashboard shortcut: visible entry point; owner.html still enforces authentication and role. */
.head-actions .owner-link {
  display: inline-flex !important;
  align-items: center !important;
  visibility: visible !important;
  opacity: 1 !important;
}
.head-actions .owner-link[hidden] { display: none !important; }
"""
css.write_text(source, encoding='utf-8')

style = '''<style id="kix-asia-logo-final">
/* KIX Asiacell white logo: final override after all linked stylesheets. */
.kix-footer-payment-item img.kix-payment-brand.asia {
  background: transparent !important;
  padding: 9px !important;
  filter: brightness(0) invert(1) !important;
  object-fit: contain !important;
  border: 0 !important;
}
</style>'''
html = re.sub(r'\n?<style id="kix-asia-logo-final">[\s\S]*?</style>\n?', '', html, flags=re.I)
if '</head>' not in html:
    raise SystemExit('KIX mobile/owner patch: head closing tag not found')
html = html.replace('</head>', style + '\n</head>', 1)
index.write_text(html, encoding='utf-8')
print('KIX mobile scrolling, owner shortcut, and Asiacell logo patch installed.')
