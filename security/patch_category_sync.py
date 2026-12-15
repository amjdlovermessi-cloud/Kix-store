from pathlib import Path
import sys
site = Path(sys.argv[1])
store = site / "store.js"
if not store.is_file():
    raise SystemExit("KIX category sync patch: store.js not found")
source = store.read_text(encoding="utf-8")
old = "if(results[0].status==='fulfilled'&&!results[0].value.error&&results[0].value.data?.length){categories=results[0].value.data;try{renderCategories();}catch(e){console.error('KIX categories render failed',e);const el=$('#categoryGrid');if(el)el.innerHTML='<div class=\"loading\">خطأ عرض الأقسام: '+String(e&&e.message||e)+'</div>';}}"
new = "if(results[0].status==='fulfilled'&&!results[0].value.error&&Array.isArray(results[0].value.data)){categories=results[0].value.data;try{renderCategories();}catch(e){console.error('KIX categories render failed',e);const el=$('#categoryGrid');if(el)el.innerHTML='<div class=\"loading\">خطأ عرض الأقسام: '+String(e&&e.message||e)+'</div>';}}"
count = source.count(old)
if count != 1:
    raise SystemExit(f"KIX category sync patch: expected one category fallback guard, found {count}")
store.write_text(source.replace(old, new), encoding="utf-8")
print("KIX category sync fixed: successful empty results now clear fallback categories.")
