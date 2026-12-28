from pathlib import Path
import sys
site = Path(sys.argv[1])
store = site / "store.js"
if not store.is_file():
    raise SystemExit("KIX category sync patch: store.js not found")
source = store.read_text(encoding="utf-8")
old = "results[0].value.data?.length)"
new = "Array.isArray(results[0].value.data))"
count = source.count(old)
if count != 1:
    raise SystemExit(f"KIX category sync patch: expected one category fallback guard, found {count}")
store.write_text(source.replace(old, new), encoding="utf-8")
print("KIX category sync fixed: successful empty results now clear fallback categories.")

# Guard category deletion in the owner panel, and enforce the same rule in the database.
admin = site / "admin.js"
if admin.is_file():
    source = admin.read_text(encoding="utf-8")
    old_delete = """async function deleteCategory(id){if(!confirm('حذف القسم؟ يجب ألا يحتوي على منتجات.'))return;let {error}=await sb.from('categories').delete().eq('id',id);if(error)toast(error.message);else{toast('تم حذف القسم');loadCategories();}}"""
    new_delete = """async function deleteCategory(id){if(!confirm('حذف القسم؟ يجب ألا يحتوي على منتجات.'))return;const {count,error:countError}=await sb.from('products').select('id',{count:'exact',head:true}).eq('category_id',id);if(countError)return toast(countError.message);if((count||0)>0)return toast('لا يمكن حذف قسم يحتوي على منتجات. انقل المنتجات إلى قسم آخر أولاً.');let {error}=await sb.from('categories').delete().eq('id',id);if(error)toast(error.message);else{toast('تم حذف القسم');loadCategories();}}"""
    if old_delete in source:
        source = source.replace(old_delete, new_delete, 1)
    elif new_delete not in source:
        raise SystemExit("KIX category sync patch: deleteCategory source anchor not found")
    admin.write_text(source, encoding="utf-8")
