from pathlib import Path
import re, tempfile, zipfile
root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="kix-bootstrap-inspect-") as tmp:
    with zipfile.ZipFile(root/"Kix-Store-Ready-to-Upload.zip") as z:
        name=next(n for n in z.namelist() if n.endswith("/store.js") or n=="store.js")
        lines=z.read(name).decode("utf-8","replace").splitlines()
        patterns=("Promise.all","from('products')","from('categories')","fallbackProducts","products=","categories=","results[")
        for i,line in enumerate(lines):
            if any(p in line for p in patterns):
                safe=re.sub(r"(?i)(apikey|service_role|secret|token)(['\" ]*[:=]['\" ]*)[^,; ]+",r"\1\2[REDACTED]",line)
                safe=re.sub(r"\d{7,}","[NUMBER]",safe)
                print(f"STORE_LINE_{i+1}: {safe[:4000]}")
print("Store bootstrap inspection complete.")
