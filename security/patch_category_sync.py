from pathlib import Path
import sys
site = Path(sys.argv[1])
store = site / "store.js"
if not store.is_file():
    raise SystemExit("KIX category sync patch: store.js not found")
source = store.read_text(encoding="utf-8")
old = "results[0].value.data?.length)"
new = "Array.isArray(results[0].value.data))"
count = source.count(old)
if count != 1:
    raise SystemExit(f"KIX category sync patch: expected one category fallback guard, found {count}")
store.write_text(source.replace(old, new), encoding="utf-8")
print("KIX category sync fixed: successful empty results now clear fallback categories.")
