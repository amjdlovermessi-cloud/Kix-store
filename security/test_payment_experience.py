from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent.parent
source = (root / "kix-payment-experience.js").read_text(encoding="utf-8")

assert "const groups=$$('.kix-footer-payment-item');" in source, "Asiacell duplicate scan must use querySelectorAll"
assert "const groups=$('.kix-footer-payment-item');" not in source, "Single-element query cannot be iterated with forEach"
assert "groups.forEach(item=>" in source, "Duplicate cleanup loop is missing"
patcher = (root / "security/patch_payment_experience.py").read_text(encoding="utf-8")
assert 'old_reset = "e.currentTarget.reset()"' in patcher
assert 'new_reset = "e.target.reset()"' in patcher
assert 'js = js.replace(old_reset, new_reset, 1)' in patcher
featureBundle = (root / "kix-new-features.js").read_text(encoding="utf-8")
assert "syncAsiacellCardInstructions" in featureBundle
assert 'data-payment-select="asiacell_card"' in featureBundle
assert "paymentGrid.appendChild(card)" in featureBundle
orderFunction = (root / "supabase/functions/create-order/index.ts").read_text(encoding="utf-8")
assert "'asiacell_card'" in orderFunction
assert "حوّل المبلغ إلى رقم بطاقة آسياسيل ماستر كارد المعروض أدناه" in featureBundle
assert (root / "security/test_checkout_archive.py").is_file(), "Checkout archive regression test is missing"
subprocess.run(["node", "--check", str(root / "kix-new-features.js")], check=True, capture_output=True, text=True)
subprocess.run(["node", "--check", str(root / "kix-payment-experience.js")], check=True, capture_output=True, text=True)
print("Payment experience regression checks passed.")
