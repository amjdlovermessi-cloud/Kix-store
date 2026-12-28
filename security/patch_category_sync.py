from pathlib import Path
import re
import sys

site = Path(sys.argv[1])
store = site / "store.js"
if not store.is_file():
    raise SystemExit("KIX catalog patch: store.js not found")
source = store.read_text(encoding="utf-8")

# Remove the hard-coded sample catalog. A failed/empty database query must never
# turn into fake purchasable products or categories.
bootstrap = re.compile(r"const cats=\[.*?let categories=cats, products=fallbackProducts,", re.S)
source, removed = bootstrap.subn("let categories=[], products=[],", source, count=1)
if removed == 0 and "let categories=[], products=[]," not in source:
    raise SystemExit("KIX catalog patch: fallback catalog source anchor not found")

# Replace the data loader so successful empty results clear the UI and failed
# requests display a retry affordance instead of sample catalog content.
load_data = re.compile(r"async function loadData\(\)\{.*?\}\s*function renderCategories\(\)", re.S)
new_loader = """async function loadData(){let dataError=false;if(sb){try{let [c,p,s]=await Promise.all([sb.from('categories').select('*').eq('active',true).order('sort_order'),sb.from('products').select('*').eq('active',true).order('sort_order'),sb.from('site_settings').select('key,value')]);if(!c.error&&Array.isArray(c.data))categories=c.data;else{categories=[];dataError=true;console.error('KIX categories load failed',c.error);}if(!p.error&&Array.isArray(p.data))products=p.data;else{products=[];dataError=true;console.error('KIX products load failed',p.error);}if(!s.error&&Array.isArray(s.data))s.data.forEach(x=>settings[x.key]=x.value);document.querySelectorAll('a[href^="https://wa.me/"]').forEach(a=>a.href='https://wa.me/'+settings.whatsapp_number);document.querySelectorAll('a[href^="https://t.me/"]').forEach(a=>a.href='https://t.me/'+settings.telegram_username);}catch(e){categories=[];products=[];dataError=true;console.warn('KIX catalog load failed',e)}}else{categories=[];products=[];dataError=true;}renderCategories();renderProducts();renderCart();updatePaymentInfo();let notice=$('#kixCatalogError');if(dataError){if(!notice){notice=document.createElement('div');notice.id='kixCatalogError';notice.className='loading';const grid=$('#productGrid');if(grid?.parentElement)grid.parentElement.insertBefore(notice,grid);}notice.innerHTML='تعذر تحميل بعض بيانات المتجر. تحقق من الاتصال ثم أعد المحاولة. <button type="button" id="kixRetryCatalog">إعادة المحاولة</button>';$('#kixRetryCatalog')?.addEventListener('click',loadData,{once:true});}else if(notice)notice.remove();}
function renderCategories()"""
source, loader_count = load_data.subn(new_loader, source, count=1)
if loader_count == 0 and "kixCatalogError" not in source:
    raise SystemExit("KIX catalog patch: loadData source anchor not found")

# Keep the category list empty when Supabase successfully returns an empty array.
if "results[0].value.data?.length" in source:
    old = "results[0].value.data?.length)"
    new = "Array.isArray(results[0].value.data))"
    if source.count(old) != 1:
        raise SystemExit("KIX category sync patch: expected one category fallback guard")
    source = source.replace(old, new, 1)

store.write_text(source, encoding="utf-8")
print("KIX catalog patch applied: no fake products/categories; database errors show retry.")

# Guard category deletion in the owner panel as a second layer to the FK restriction.
admin = site / "admin.js"
if admin.is_file():
    admin_source = admin.read_text(encoding="utf-8")
    old_delete = """async function deleteCategory(id){if(!confirm('حذف القسم؟ يجب ألا يحتوي على منتجات.'))return;let {error}=await sb.from('categories').delete().eq('id',id);if(error)toast(error.message);else{toast('تم حذف القسم');loadCategories();}}"""
    new_delete = """async function deleteCategory(id){if(!confirm('حذف القسم؟ يجب ألا يحتوي على منتجات.'))return;const {count,error:countError}=await sb.from('products').select('id',{count:'exact',head:true}).eq('category_id',id);if(countError)return toast(countError.message);if((count||0)>0)return toast('لا يمكن حذف قسم يحتوي على منتجات. انقل المنتجات إلى قسم آخر أولاً.');let {error}=await sb.from('categories').delete().eq('id',id);if(error)toast(error.message);else{toast('تم حذف القسم');loadCategories();}}"""
    if old_delete in admin_source:
        admin_source = admin_source.replace(old_delete, new_delete, 1)
    elif new_delete not in admin_source:
        raise SystemExit("KIX category sync patch: deleteCategory source anchor not found")
    admin.write_text(admin_source, encoding="utf-8")
