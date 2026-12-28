from pathlib import Path
import re,tempfile,zipfile
root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-settings-inspect-") as tmp:
 with zipfile.ZipFile(root/"Kix-Store-Ready-to-Upload.zip") as z:
  for wanted in ("owner.html","admin.js"):
   name=next(n for n in z.namelist() if n.endswith("/"+wanted) or n==wanted)
   lines=z.read(name).decode("utf-8","replace").splitlines()
   print("FILE",wanted,"LINES",len(lines))
   for i,line in enumerate(lines):
    if any(k in line for k in ("settingsForm","loadSettings","asiacell_number","saveSettings")):
     line=re.sub(r"\d{7,}","[NUMBER]",line)
     print(f"{i+1}: {line[:5000]}")
print("KIX owner settings inspection complete.")
