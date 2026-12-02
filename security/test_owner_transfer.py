from pathlib import Path
import subprocess
import sys
import tempfile

root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-owner-transfer-") as tmp:
    site=Path(tmp)
    (site/"owner.html").write_text('<html><body><script src="admin.js" defer></script></body></html>',encoding="utf-8")
    subprocess.run([sys.executable,str(root/"security"/"patch_owner_transfer.py"),str(site)],cwd=root,check=True,capture_output=True,text=True)
    html=(site/"owner.html").read_text(encoding="utf-8")
    assert "kix-owner-transfer.js" in html
    assert "kix-admin-staff.js" in html
    assert (site/"kix-owner-transfer.js").is_file()
    assert (site/"kix-admin-staff.js").is_file()
    subprocess.run(["node","--check",str(site/"kix-owner-transfer.js")],check=True,capture_output=True,text=True)
print("Owner transfer injection test passed.")
