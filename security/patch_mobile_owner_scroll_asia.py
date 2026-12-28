from pathlib import Path
import re
import sys

site = Path(sys.argv[1] if len(sys.argv) > 1 else 'site')
index = site / 'index.html'
if not index.is_file():
    raise SystemExit('KIX mobile/owner patch: index.html not found')

html = index.read_text(encoding='utf-8')
script = r'''<script id="kix-owner-shortcut-gate">
(()=>{
  const link=document.querySelector('.head-actions .owner-link');
  if(!link)return;
  let client=null,attempts=0,busy=false;
  const setOwner=value=>{link.hidden=!value;link.setAttribute('aria-hidden',String(!value));};
  setOwner(false);
  const retry=()=>{if(attempts++<30)setTimeout(check,500);};
  async function check(){
    if(busy)return;
    if(!window.supabase?.createClient||!window.KIX_CONFIG?.supabaseUrl||!window.KIX_CONFIG?.supabaseAnonKey){retry();return;}
    busy=true;
    try{
      client ||= window.supabase.createClient(window.KIX_CONFIG.supabaseUrl,window.KIX_CONFIG.supabaseAnonKey);
      const {data:{session},error:sessionError}=await client.auth.getSession();
      if(sessionError||!session?.user){setOwner(false);retry();return;}
      const {data:profile,error}=await client.from('profiles').select('role').eq('id',session.user.id).maybeSingle();
      if(error){setOwner(false);retry();return;}
      setOwner(profile?.role==='owner');
      attempts=0;
    }catch(_){setOwner(false);retry();}
    finally{busy=false;}
  }
  check();
  const authClient=()=>{if(!client&&window.supabase?.createClient&&window.KIX_CONFIG?.supabaseUrl)client=window.supabase.createClient(window.KIX_CONFIG.supabaseUrl,window.KIX_CONFIG.supabaseAnonKey);return client;};
  const bind=()=>{const c=authClient();if(!c||link.dataset.authBound)return;if(c.auth.onAuthStateChange){c.auth.onAuthStateChange((_event,session)=>{if(!session)setOwner(false);else setTimeout(check,0);});link.dataset.authBound='1';}};
  const bindTimer=setInterval(()=>{bind();if(link.dataset.authBound)clearInterval(bindTimer);},250);
  window.addEventListener('focus',()=>{attempts=0;check();});
  window.addEventListener('pageshow',()=>{attempts=0;check();});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden){attempts=0;check();}});
})();
</script>'''
new_script = re.sub(r'<script\s+id=["\']kix-owner-shortcut-gate["\']>[\s\S]*?</script>', script, html, count=1, flags=re.I)
if new_script == html:
    if '</body>' not in html:
        raise SystemExit('KIX mobile/owner patch: body closing tag not found')
    html = html.replace('</body>', script + '\n</body>', 1)
else:
    html = new_script
index.write_text(html, encoding='utf-8')

# A single document scroll root avoids Android treating the body as a second
# nested vertical scroller. clip does not create a scroll container.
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
css.write_text(source, encoding='utf-8')

# Render the official Asiacell mark in white on its brand-red tile.
payment_css = site / 'kix-payment-experience.css'
if not payment_css.is_file():
    raise SystemExit('KIX mobile/owner patch: kix-payment-experience.css missing')
p = payment_css.read_text(encoding='utf-8')
p = re.sub(r'/\* KIX Asiacell white logo v2 \*/[\s\S]*$', '', p).rstrip()
p += '''

/* KIX Asiacell white logo v2 */
.kix-footer-payment-item .kix-payment-brand.asia {
  background: #ed1c2e !important;
  padding: 9px !important;
  filter: brightness(0) invert(1) !important;
  object-fit: contain !important;
  border: 0 !important;
}
'''
payment_css.write_text(p, encoding='utf-8')
print('KIX mobile scrolling, owner shortcut, and Asiacell logo patch installed.')
