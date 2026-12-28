from pathlib import Path
import re

root = Path(__file__).resolve().parent.parent
source = (root / "supabase/functions/kix-telegram-admin/index.ts").read_text(encoding="utf-8")
assert re.search(r"const\\s+ADMIN_SECRET\\s*=", source) is None, "Admin secret must not be hard-coded in source"
assert 'const ADMIN_SECRET_ENV = "KIX_ADMIN_SECRET";' in source
assert 'Deno.env.get(ADMIN_SECRET_ENV)' in source
assert 'configuredAdminSecret.length < 32' in source
assert 'constantTimeEqual(suppliedAdminSecret, configuredAdminSecret)' in source
print("KIX admin secret externalization checks passed.")
