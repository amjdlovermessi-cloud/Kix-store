from pathlib import Path
import shutil,subprocess,sys,tempfile
root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as t:
 b=Path(t);(b/'security').mkdir();shutil.copy2(root/'security/patch_owner_content.py',b/'security/patch_owner_content.py')
 for n in ('kix-owner-content.js','kix-owner-content.css','kix-store-content.js','kix-store-content.css'):shutil.copy2(root/n,b/n)
 s=b/'site';s.mkdir();(s/'index.html').write_text('<html><head></head><body><main></main></body></html>');(s/'owner.html').write_text('<html><head></head><body></body></html>')
 subprocess.run([sys.executable,str(b/'security/patch_owner_content.py'),str(s)],check=True)
 assert 'kix-store-content.js' in (s/'index.html').read_text()
 assert 'kix-owner-content.js' in (s/'owner.html').read_text()
 for n in ('kix-owner-content.js','kix-store-content.js'):subprocess.run(['node','--check',str(root/n)],check=True)
print('Owner content patch test passed')