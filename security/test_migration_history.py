from pathlib import Path

root = Path(__file__).resolve().parent.parent
directory = root / "supabase/migrations"
expected = ["20261107100215","20261107100225","20261107100348","20261125164623","20261127172801","20261128204510","20261201165618","20261201170336","20261201170354","20261202171549","20261202172138","20261205180814","20261207170449","20261228170000"]
files = sorted(p.name for p in directory.glob("*.sql"))
versions = {name[:14] for name in files if len(name) > 15 and name[:14].isdigit() and name[14] == "_"}
missing = sorted(set(expected) - versions)
assert not missing, f"Missing KIX migration versions: {missing}"
assert all(len(name) > 19 and name[:14].isdigit() and name[14] == "_" and name.endswith(".sql") for name in files), f"Noncanonical migration filename found: {files}"
assert (root / "supabase/seed/20261105_supplier_catalog.sql").is_file(), "Supplier catalog seed was not separated from schema migrations"
assert (root / "supabase/README.md").is_file(), "Database migration provenance documentation is missing"
print(f"KIX migration reconciliation passed: {len(expected)} production/proposed versions represented.")
