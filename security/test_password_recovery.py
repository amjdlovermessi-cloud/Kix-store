from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-password-recovery-") as tmp:
    site = Path(tmp)
    (site / "owner.html").write_text('<html><head></head><body><div id="loginCard"><form><input type="email" name="email"><input type="password" name="password"><button type="submit">دخول</button></form></div></body></html>', encoding="utf-8")
    subprocess.run([sys.executable, str(root / "security" / "patch_password_recovery.py"), str(site)], cwd=root, check=True, capture_output=True, text=True)
    html = (site / "owner.html").read_text(encoding="utf-8")
    assert "kix-password-recovery.js" in html
    js = (site / "kix-password-recovery.js").read_text(encoding="utf-8")
    assert "resetPasswordForEmail" in js
    assert "PASSWORD_RECOVERY" in js
    assert "updateUser({password})" in js
    assert "store_role" not in js and "profiles" not in js
    subprocess.run(["node", "--check", str(site / "kix-password-recovery.js")], check=True, capture_output=True, text=True)
print("KIX password recovery injection test passed.")
