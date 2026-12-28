from pathlib import Path
import re, tempfile, zipfile
root=Path(__file__).resolve().parent.parent
archive=root/"Kix-Store-Ready-to-Upload.zip"
with tempfile.TemporaryDirectory(prefix="kix-audit-snippets-") as tmp:
    with zipfile.ZipFile(archive) as z:
        for wanted in ("store.js","admin.js"):
            candidates=[n for n in z.namelist() if n.endswith("/"+wanted) or n==wanted]
            if not candidates: 
                print("MISSING",wanted); continue
            content=z.read(candidates[0]).decode("utf-8","replace")
            lines=content.splitlines()
            patterns=("1520","1552","fc-27","fallback","currentTarget.reset","deleteCategory","category_id","categoryId","removeCategory","delete category")
            found=[i for i,line in enumerate(lines) if any(p.lower() in line.lower() for p in patterns)]
            print("FILE",wanted,"LINES",len(lines),"MATCHES",len(found))
            shown=set()
            for i in found:
                for j in range(max(0,i-1),min(len(lines),i+2)):
                    if j in shown: continue
                    shown.add(j)
                    line=re.sub(r"(?i)(apikey|service_role|secret|token)(['\" ]*[:=]['\" ]*)[^,; ]+",r"\1\2[REDACTED]",lines[j])
                    line=re.sub(r"\d{7,}","[NUMBER]",line)
                    print(f"{j+1}: {line[:700]}")
print("KIX archive source inspection complete.")
