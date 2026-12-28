from pathlib import Path
import re
import sys

site = Path(sys.argv[1])
owner_page = site / "owner.html"
if not owner_page.is_file():
    raise SystemExit("KIX currency settings patch: owner.html not found")

owner_html = owner_page.read_text(encoding="utf-8")
rate_field = '<label>سعر الدولار مقابل الدينار العراقي<input name="usd_iqd_rate" type="number" min="500" max="10000" step="1" inputmode="numeric" required><small>السعر المستخدم لتحويل عرض الأسعار فقط.</small></label>'
if 'name="usd_iqd_rate"' not in owner_html:
    owner_html, count = re.subn(
        r"""(<form\b[^>]*\bid=["']settingsForm["'][^>]*>)""",
        lambda match: match.group(1) + rate_field,
        owner_html,
        count=1,
        flags=re.I
    )
    if count != 1:
        raise SystemExit("KIX currency settings patch: owner settings form was not found")
    owner_page.write_text(owner_html, encoding="utf-8")
print("KIX owner exchange-rate setting installed.")
