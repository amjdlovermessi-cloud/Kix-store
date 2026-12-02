from pathlib import Path
import re
import sys

root=Path(sys.argv[1] if len(sys.argv)>1 else "site")
for name in ("kix-admin-staff.js","kix-owner-transfer.js"):
    source=Path(name)
    if not source.is_file():
        raise SystemExit(f"Missing source asset: {source}")
    (root/name).write_text(source.read_text(encoding="utf-8"),encoding="utf-8")

owner=root/"owner.html"
html=owner.read_text(encoding="utf-8")
for name,version in (("kix-admin-staff.js","20261202-2"),("kix-owner-transfer.js","20261202-1")):
    if name not in html:
        html=re.sub(r'(<script[^>]+src=["\']admin\.js["\'][^>]*></script>)',
                    r'\1<script src="'+name+'?v='+version+'" defer></script>',html,count=1,flags=re.I)
owner.write_text(html,encoding="utf-8")
