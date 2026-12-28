from pathlib import Path

root = Path(__file__).resolve().parent.parent
source = (root / "kix-payment-experience.js").read_text(encoding="utf-8")

assert "const groups=$$('.kix-footer-payment-item');" in source, "Asiacell duplicate scan must use querySelectorAll"
assert "const groups=$('.kix-footer-payment-item');" not in source, "Single-element query cannot be iterated with forEach"
assert "groups.forEach(item=>" in source, "Duplicate cleanup loop is missing"
print("Payment experience regression checks passed.")
