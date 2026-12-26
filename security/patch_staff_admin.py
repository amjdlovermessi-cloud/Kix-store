from pathlib import Path
import re
import sys

root=Path(sys.argv[1] if len(sys.argv)>1 else "site")
staff_source=Path("kix-admin-staff.js")
(root/"kix-admin-staff.js").write_text(staff_source.read_text(encoding="utf-8"),encoding="utf-8")
admin=root/"admin.js"
src=admin.read_text(encoding="utf-8")
src=src.replace("let cats=[],products=[];","let cats=[],products=[],permissions={manage_products:false,edit_prices:false,manage_orders:false},isOwner=false;")
m=re.search(r"async function enter\(\)\{.*?\}\nasync function loadProducts",src)
if not m: raise SystemExit("admin enter() not found")
enter="""async function enter(){let {data:{user}}=await sb.auth.getUser();let {data:profile,error}=await sb.from('profiles').select('role,display_name').eq('id',user.id).single();if(error){await sb.auth.signOut();showError('تعذر التحقق من صلاحيات الحساب.');return;}isOwner=profile?.role==='owner';if(isOwner){permissions={manage_products:true,edit_prices:true,manage_orders:true};}else{let {data:staff}=await sb.from('store_staff').select('permissions,active').eq('user_id',user.id).maybeSingle();if(!staff?.active){await sb.auth.signOut();showError('هذا الحساب ليس لديه صلاحية إدارة.');return;}permissions={manage_products:staff.permissions?.manage_products===true,edit_prices:staff.permissions?.edit_prices===true,manage_orders:staff.permissions?.manage_orders===true};if(!Object.values(permissions).some(Boolean)){await sb.auth.signOut();showError('لم يمنحك المالك أي صلاحية بعد.');return;}}$('#loginCard').hidden=true;$('#adminPanel').hidden=false;$('#adminIdentity').textContent='مرحباً '+(profile.display_name||user.email)+' · '+(isOwner?'مالك المتجر':'أدمن المتجر');applyStaffUI();const jobs=[];if(permissions.manage_products||permissions.edit_prices)jobs.push(loadProducts());if(permissions.manage_products)jobs.push(loadCategories());if(permissions.manage_orders)jobs.push(loadOrders());if(isOwner)jobs.push(loadSettings());await Promise.all(jobs);}
function applyStaffUI(){const show=(tab,yes)=>{const b=document.querySelector('.admin-tabs [data-tab="'+tab+'"]');if(b)b.hidden=!yes;const pane=document.getElementById('pane-'+tab);if(pane)pane.hidden=!yes;};show('products',permissions.manage_products||permissions.edit_prices);show('categories',permissions.manage_products);show('orders',permissions.manage_orders);show('settings',isOwner);const add=$('#addProduct');if(add)add.hidden=!permissions.manage_products;const cat=$('#addCategory');if(cat)cat.hidden=!permissions.manage_products;}
async function loadProducts"""
src=src[:m.start()]+enter+src[m.end():]
helper="""function applyProductPermissionButtons(){const host=$('#adminProducts');if(!host)return;host.querySelectorAll('[data-edit-product]').forEach(edit=>{const row=edit.closest('.admin-row'),del=row?.querySelector('[data-delete-product]');if(permissions.manage_products){edit.hidden=false;if(del)del.hidden=false;return;}edit.hidden=true;if(del)del.hidden=true;if(!permissions.edit_prices||row.querySelector('[data-edit-price-only]'))return;const b=document.createElement('button');b.type='button';b.dataset.editPriceOnly=edit.dataset.editProduct;b.textContent='تعديل السعر';row.querySelector('.row-actions')?.append(b);b.onclick=async()=>{const p=products.find(x=>x.id===b.dataset.editPriceOnly);if(!p)return;const raw=prompt('السعر الجديد بالدينار العراقي:',String(p.price_iqd));if(raw===null)return;const price=Number(String(raw).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[^0-9]/g,''));if(!Number.isSafeInteger(price)||price<0)return toast('أدخل سعراً صحيحاً.');const {error}=await sb.from('products').update({price_iqd:price}).eq('id',p.id);if(error)return toast(error.message);toast('تم تحديث السعر');loadProducts();};});}
"""
src=src.replace("async function loadProducts",helper+"async function loadProducts",1)
needle="$('#adminProducts').querySelectorAll('[data-delete-product]').forEach(b=>b.onclick=()=>deleteProduct(b.dataset.deleteProduct));}"
if needle not in src: raise SystemExit("product handlers not found")
src=src.replace(needle,needle[:-1]+"applyProductPermissionButtons();}",1)
src=src.replace("$('#addProduct').onclick=()=>{","$('#addProduct').onclick=()=>{if(!permissions.manage_products)return;")
src=src.replace("$('#addCategory').onclick=()=>{","$('#addCategory').onclick=()=>{if(!permissions.manage_products)return;")
src=src.replace("$('#settingsForm').onsubmit=saveSettings;","$('#settingsForm').onsubmit=e=>{if(!isOwner){e.preventDefault();return;}saveSettings(e);};")
admin.write_text(src,encoding="utf-8")
owner=root/"owner.html"
html=owner.read_text(encoding="utf-8")
if "kix-admin-staff.js" not in html:
 html=html.replace('<script src="admin.js" defer></script>','<script src="admin.js" defer></script><script src="kix-admin-staff.js?v=20261127-1" defer></script>')
owner.write_text(html,encoding="utf-8")
for page in root.rglob("*.html"):
 page_text=page.read_text(encoding="utf-8")
 page_text=re.sub(r"kix-brand-refresh\.css\?v=[^\"']+", "kix-brand-refresh.css?v=20261215-1", page_text)
 page.write_text(page_text,encoding="utf-8")
cssfile=root/"kix-brand-refresh.css"
css=cssfile.read_text(encoding="utf-8")
# Show the dashboard shortcut only after Supabase confirms the signed-in account
# is the store owner. CSS overrides the legacy mobile display:none rule.
css += """
/* Owner shortcut is controlled by the verified owner session. */
html body .head-actions .owner-link{display:inline-flex!important;align-items:center;visibility:visible!important;opacity:1!important}
html body .head-actions .owner-link[hidden]{display:none!important}
"""
cssfile.write_text(css,encoding="utf-8")
index=root/"index.html"
if index.is_file():
 html=index.read_text(encoding="utf-8")
 gate="""<script id="kix-owner-shortcut-gate">
(()=>{const link=document.querySelector('.head-actions .owner-link');if(!link)return;link.hidden=true;const run=async(retry=0)=>{try{if(!window.supabase?.createClient||!window.KIX_CONFIG?.supabaseUrl){if(retry<80){setTimeout(()=>run(retry+1),100);return;}return;}const client=window.supabase.createClient(window.KIX_CONFIG.supabaseUrl,window.KIX_CONFIG.supabaseAnonKey);const {data:{user}}=await client.auth.getUser();if(!user)return;const {data:profile}=await client.from('profiles').select('role').eq('id',user.id).maybeSingle();if(profile?.role==='owner')link.hidden=false;}catch(_){link.hidden=true;}};run();window.addEventListener('focus',run);})();
</script>"""
 if "kix-owner-shortcut-gate" not in html:
  html=html.replace("</body>",gate+"\n</body>")
 index.write_text(html,encoding="utf-8")
