from pathlib import Path
import shutil, subprocess, sys, tempfile
root = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-category-sync-") as tmp:
    site = Path(tmp)
    shutil.copy2(root / "security/patch_category_sync.py", site / "patch_category_sync.py")
    original = """if(results[0].status==='fulfilled'&&!results[0].value.error&&results[0].value.data?.length){categories=results[0].value.data;try{renderCategories();}catch(e){console.error('KIX categories render failed',e);const el=$('#categoryGrid');if(el)el.innerHTML='<div class=\\"loading\\">خطأ عرض الأقسام: '+String(e&&e.message||e)+'</div>';}}"""
    (site / "store.js").write_text(original, encoding="utf-8")
    subprocess.run([sys.executable, str(site / "patch_category_sync.py"), str(site)], check=True, capture_output=True, text=True)
    updated = (site / "store.js").read_text(encoding="utf-8")
    assert "Array.isArray(results[0].value.data)" in updated
    assert "results[0].value.data?.length" not in updated
print("KIX category sync regression test passed.")
