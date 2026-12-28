from pathlib import Path
import shutil, subprocess, sys, tempfile
root = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-category-sync-") as tmp:
    site = Path(tmp)
    shutil.copy2(root / "security/patch_category_sync.py", site / "patch_category_sync.py")
    original = """const cats=[['ps5','PlayStation','PS5','ps5.webp']].map((c,i)=>({id:c[0],slug:c[0],name:c[1],subtitle:c[2],image_url:'assets/categories/'+c[3],sort_order:i}));const fallbackProducts=[['fc-27','EA SPORTS FC 27 PS5','fc','75000','fc-27.webp','منتج تجريبي']].map((p,i)=>({id:p[0],name:p[1],category_id:p[2],price_iqd:+p[3],image_url:'assets/products/'+p[4],description:p[5],badge:i<3?'الأكثر طلباً':'',active:true,sort_order:i}));let categories=cats, products=fallbackProducts, cart=[];\nasync function loadData(){if(sb){try{let [c,p,s]=await Promise.all([sb.from('categories').select('*').eq('active',true).order('sort_order'),sb.from('products').select('*').eq('active',true).order('sort_order'),sb.from('site_settings').select('key,value')]);if(!c.error&&c.data?.length)categories=c.data;if(!p.error&&p.data)products=p.data;if(!s.error&&s.data)s.data.forEach(x=>settings[x.key]=x.value);}catch(e){console.warn(e)}}renderCategories();renderProducts();renderCart();updatePaymentInfo();}\nfunction renderCategories(){}"""
    (site / "store.js").write_text(original, encoding="utf-8")
    admin_original = """async function deleteCategory(id){if(!confirm('حذف القسم؟ يجب ألا يحتوي على منتجات.'))return;let {error}=await sb.from('categories').delete().eq('id',id);if(error)toast(error.message);else{toast('تم حذف القسم');loadCategories();}}"""
    (site / "admin.js").write_text(admin_original, encoding="utf-8")
    subprocess.run([sys.executable, str(root / "security/patch_category_sync.py"), str(site)], check=True, capture_output=True, text=True)
    updated = (site / "store.js").read_text(encoding="utf-8")
    assert "fallbackProducts" not in updated and "const cats=" not in updated
    assert "let categories=[], products=[]" in updated
    assert "Array.isArray(c.data)" in updated and "Array.isArray(p.data)" in updated
    assert "kixCatalogError" in updated and "kixRetryCatalog" in updated
    admin = (site / "admin.js").read_text(encoding="utf-8")
    assert "select('id',{count:'exact',head:true})" in admin
    assert "لا يمكن حذف قسم يحتوي على منتجات" in admin
print("KIX catalog fallback and category deletion regression test passed.")
