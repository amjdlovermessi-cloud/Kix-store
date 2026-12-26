from pathlib import Path
import shutil,subprocess,sys,tempfile
root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix='kix-experience-') as tmp:
 base=Path(tmp);(base/'security').mkdir()
 shutil.copy2(root/'security/patch_storefront_experience.py',base/'security/patch_storefront_experience.py')
 for name in ('kix-nexus-store.css','kix-storefront-tools.js'):shutil.copy2(root/name,base/name)
 site=base/'site';(site/'admin').mkdir(parents=True)
 (site/'index.html').write_text('<html><head><title>KIX</title></head><body><div class="filters"><input id="productSearch"><select id="categoryFilter"></select></div><div id="productGrid"></div></body></html>',encoding='utf-8')
 (site/'admin'/'index.html').write_text('<html><head><title>Admin</title></head><body></body></html>',encoding='utf-8')
 cmd=[sys.executable,str(base/'security/patch_storefront_experience.py'),str(site)]
 subprocess.run(cmd,check=True,capture_output=True,text=True)
 home=(site/'index.html').read_text(encoding='utf-8');admin=(site/'admin'/'index.html').read_text(encoding='utf-8')
 assert 'kix-nexus-store.css?v=20261226-2' in home and 'kix-storefront-tools.js?v=20261226-2' in home
 assert 'touch-action: pan-y pinch-zoom !important' in (site/'kix-nexus-store.css').read_text(encoding='utf-8')
 assert 'overflow-y: auto !important' in (site/'kix-nexus-store.css').read_text(encoding='utf-8')
 assert '\\\\n/* Native mobile scrolling:' not in (site/'kix-nexus-store.css').read_text(encoding='utf-8')
 assert 'href="../kix-nexus-store.css?v=20261226-2"' in admin
 assert (site/'kix-nexus-store.css').is_file() and (site/'kix-storefront-tools.js').is_file()
 css_once=(site/'kix-nexus-store.css').read_text(encoding='utf-8')
 subprocess.run(cmd,check=True,capture_output=True,text=True)
 assert (site/'index.html').read_text(encoding='utf-8')==home
 assert (site/'kix-nexus-store.css').read_text(encoding='utf-8')==css_once
print('KIX storefront experience regression test passed.')
