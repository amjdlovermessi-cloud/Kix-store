from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

root=Path(__file__).resolve().parent.parent
archive=root/"Kix-Store-Ready-to-Upload.zip"
patch=root/"security"/"patch_staff_admin.py"
with tempfile.TemporaryDirectory(prefix="kix-staff-test-") as tmp:
    site=Path(tmp)
    with zipfile.ZipFile(archive) as z:
        for name in ("admin.js","owner.html"):
            target=site/name
            target.write_bytes(z.read(name))
    (site/"kix-brand-refresh.css").write_text((root/"kix-brand-refresh.css").read_text(encoding="utf-8"),encoding="utf-8")
    (site/"index.html").write_text('<html><head><link rel="stylesheet" href="kix-brand-refresh.css?v=old"><script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script><script src="config.js"></script></head><body><div class="head-actions"><a class="owner-link" href="owner.html">لوحة المالك</a></div></body></html>',encoding="utf-8")
    subprocess.run([sys.executable,str(patch),str(site)],check=True,capture_output=True,text=True)
    admin=(site/"admin.js").read_text(encoding="utf-8")
    owner=(site/"owner.html").read_text(encoding="utf-8")
    css=(site/"kix-brand-refresh.css").read_text(encoding="utf-8")
    assert "store_staff" in admin
    assert "data-edit-price-only" in admin
    assert "applyStaffUI" in admin
    assert "kix-admin-staff.js" in owner
    assert (site/"kix-admin-staff.js").is_file()
    assert "html body .head-actions .owner-link{display:inline-flex!important;align-items:center;visibility:visible!important;opacity:1!important}" in css
    assert "html body .head-actions .owner-link[hidden]{display:none!important}" in css
    index=(site/"index.html").read_text(encoding="utf-8")
    assert "kix-owner-shortcut-gate" in index
    assert "profile?.role==='owner'" in index
    assert "retry<80" in index
    assert "setTimeout(()=>run(retry+1),100)" in index
    assert "kix-brand-refresh.css?v=20261215-1" in (site/"index.html").read_text(encoding="utf-8")
    subprocess.run(["node","--check",str(site/"admin.js")],check=True,capture_output=True,text=True)
    subprocess.run(["node","--check",str(site/"kix-admin-staff.js")],check=True,capture_output=True,text=True)
print("Staff permissions and mobile owner link regression test passed.")
