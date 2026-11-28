from pathlib import Path
import re
import sys

site = Path(sys.argv[1]).resolve()
brand_css = site / "kix-info-pages.css"
brand_css.write_text(r"""
.info-page{width:min(100% - 28px,980px);margin:38px auto 64px}
.info-hero{position:relative;overflow:hidden;padding:clamp(24px,5vw,48px);border:1px solid var(--kix-line);border-radius:28px;background:linear-gradient(125deg,#1B2946,#0D172B);box-shadow:var(--kix-shadow)}
.info-hero:after{content:"";position:absolute;width:260px;height:260px;border-radius:50%;left:-90px;top:-130px;background:radial-gradient(circle,rgba(56,189,248,.2),transparent 68%);pointer-events:none}
.info-kicker{color:var(--kix-blue);font-size:11px;font-weight:800;letter-spacing:.14em}
.info-hero h1{font-size:clamp(28px,5vw,46px);margin:12px 0}
.info-hero p{max-width:700px;color:var(--kix-muted);font-size:15px;margin:0;line-height:1.9}
.info-content{margin-top:18px;padding:clamp(22px,4vw,40px);border:1px solid var(--kix-line);border-radius:24px;background:linear-gradient(155deg,rgba(27,41,70,.9),rgba(14,21,40,.98))}
.info-content h2{font-size:20px;margin:28px 0 9px}
.info-content h2:first-child{margin-top:0}
.info-content p,.info-content li{color:#C0CCDE;line-height:1.95}
.info-content a{color:var(--kix-blue)}
.info-content ul,.info-content ol{padding-inline-start:24px}
.info-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:13px;margin:22px 0}
.info-card{padding:19px;border:1px solid var(--kix-line);border-radius:18px;background:rgba(255,255,255,.025)}
.info-card .number{display:grid;place-items:center;width:38px;height:38px;border-radius:12px;background:rgba(56,189,248,.12);color:var(--kix-blue);font-weight:800}
.info-card h3{font-size:17px;margin:12px 0 6px}
.info-card p{font-size:13px;margin:0;color:var(--kix-muted)}
.info-note{padding:16px 18px;border:1px solid rgba(56,189,248,.22);border-radius:16px;background:rgba(56,189,248,.06);color:#D6E9F7;margin:20px 0;line-height:1.9}
.info-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px}
.info-actions a{display:inline-flex;align-items:center;justify-content:center;padding:12px 17px;border:1px solid var(--kix-line-strong);border-radius:13px;background:rgba(56,189,248,.09);color:#DDF5FF;font-weight:700}
.info-actions a.primary{background:linear-gradient(135deg,#38BDF8,#67D5F8);color:#071321;border:0}
.info-header{width:min(100% - 28px,1240px);margin:0 auto;padding:17px 0;display:flex;align-items:center;justify-content:space-between;gap:18px;border-bottom:1px solid var(--kix-line)}
.info-brand{display:flex;align-items:center;gap:10px;font:800 21px Changa,sans-serif;color:var(--kix-text)}
.info-brand img{width:42px;height:42px;object-fit:contain}
.info-nav{display:flex;flex-wrap:wrap;gap:10px 17px;font-size:13px;color:#C6D4E9}
.info-footer{border-top:1px solid var(--kix-line);background:#080D1A;padding:25px 14px;text-align:center}
.info-footer nav{display:flex;justify-content:center;flex-wrap:wrap;gap:12px 20px;margin:12px 0}
.info-footer a{font-size:13px;color:#C6D4E9}
.info-footer small{color:var(--kix-faint)}
@media(max-width:700px){.info-header{align-items:flex-start;flex-direction:column}.info-nav{gap:9px 14px}.info-grid{grid-template-columns:1fr}.info-page{margin:20px auto 38px}.info-hero{border-radius:20px}.info-content{border-radius:19px}}
""", encoding="utf-8")

pages = {
"about.html": ("من نحن", "ABOUT KIX STORE", "متجر رقمي يجمع احتياجاتك اليومية من المنتجات والخدمات الرقمية في تجربة شراء واضحة وسهلة.", """
<h2>شنو هو KIX Store؟</h2>
<p>KIX Store متجر إلكتروني متخصص بالمنتجات الرقمية، مثل البطاقات والأكواد والاشتراكات والألعاب وخدمات الشحن. نجمع الخيارات في مكان واحد ونوضح تفاصيل كل منتج حتى تختار وأنت تعرف شنو راح تستلم.</p>
<h2>شنو يهمّنا؟</h2>
<div class="info-grid"><div class="info-card"><span class="number">01</span><h3>وضوح التفاصيل</h3><p>وصف مفهوم، سعر ظاهر، وطريقة تسليم موضحة قبل إتمام الطلب.</p></div><div class="info-card"><span class="number">02</span><h3>سهولة الطلب</h3><p>تقدر تشتري كضيف بدون تعقيد إنشاء حساب.</p></div><div class="info-card"><span class="number">03</span><h3>متابعة الطلب</h3><p>رقم طلب واضح يساعدك تتابع معاملتك وتتواصل ويانا.</p></div></div>
<h2>استقلالية المتجر</h2><p>KIX Store متجر مستقل. عرض منتجات تخص منصات أو علامات تجارية أخرى لا يعني وجود شراكة أو اعتماد رسمي منها، إلا إذا ذُكر ذلك بوضوح.</p>
<div class="info-note">نصيحتنا: اقرأ وصف المنتج وشروطه وطريقة تسليمه قبل الدفع، وإذا عندك أي استفسار تواصل ويانا قبل تأكيد الطلب.</div>
"""),
"payment.html": ("طرق الدفع", "PAYMENT METHODS", "وسائل الدفع المتاحة حالياً وآلية تأكيد التحويل واستلام طلبك.", """
<p>وسائل الدفع التي تظهر أثناء إتمام الطلب هي المعتمدة للطلب. اختَر الوسيلة، واتبع تعليمات التحويل المعروضة داخل صفحة الدفع حتى تستخدم بيانات الاستلام الصحيحة.</p>
<div class="info-grid"><div class="info-card"><span class="number">A</span><h3>آسياسيل</h3><p>تحويل محلي داخل العراق. تفاصيل التحويل تظهر عند اختيار آسياسيل في صفحة إتمام الطلب.</p></div><div class="info-card"><span class="number">Q</span><h3>سوبر كي</h3><p>الدفع عبر Super Qi. اتبع رقم وتعليمات الاستلام التي تظهر عند اختيار الوسيلة.</p></div><div class="info-card"><span class="number">D</span><h3>Dizly</h3><p>وسيلة دفع للزبائن خارج العراق، وفق تفاصيل الاستلام المعروضة في صفحة الدفع.</p></div></div>
<h2>خطوات الدفع والتأكيد</h2><ol><li>أرسل طلبك من المتجر وأكمل بيانات التواصل.</li><li>اختر وسيلة الدفع واقرأ تعليمات التحويل الظاهرة.</li><li>حوّل المبلغ ثم أرفق صورة إثبات التحويل إن كانت متاحة في نموذج الدفع.</li><li>تتم مراجعة التحويل يدوياً، وبعد التأكيد تتم متابعة تسليم المنتج.</li></ol>
<div class="info-note"><strong>تنبيه:</strong> USDT وTON قد يظهران كرموز ضمن هوية وسائل الدفع في التذييل، لكنهما ليسا وسيلتي دفع مفعّلتين لإتمام الطلب حالياً. لا تحوّل إليهما ما لم تظهر تعليمات دفع رسمية داخل صفحة الطلب.</div>
<h2>هل الدفع يتأكد تلقائياً؟</h2><p>لا. إرسال الطلب أو رفع صورة الإيصال لا يعني أن التحويل تأكد تلقائياً. يتم التحقق من الدفع قبل متابعة التسليم.</p>
"""),
"contact.html": ("طرق التواصل", "CONTACT KIX", "قنوات الدعم والاستفسارات ومتابعة الطلبات.", """
<p>فريق KIX Store يستقبل استفساراتك بخصوص المنتجات والطلبات والدفع والتسليم عبر القنوات التالية.</p>
<div class="info-grid"><div class="info-card"><span class="number">WA</span><h3>واتساب</h3><p>للاستفسارات ومتابعة الطلبات.</p><div class="info-actions"><a class="primary" href="https://wa.me/9647751689317" target="_blank" rel="noopener">مراسلة واتساب</a></div></div><div class="info-card"><span class="number">TG</span><h3>تلغرام</h3><p>تواصل ويانا عبر قناة الدعم على تلغرام.</p><div class="info-actions"><a href="https://t.me/kixstore1" target="_blank" rel="noopener">فتح تلغرام</a></div></div><div class="info-card"><span class="number">@</span><h3>قبل ما تراسلنا</h3><p>جهّز رقم الطلب ورقم الهاتف المستخدم حتى نكدر نساعدك بصورة أسرع.</p></div></div>
<h2>حتى نتابع طلبك بسرعة</h2><ul><li>اكتب رقم الطلب إذا كان عندك طلب مسجل.</li><li>اشرح المشكلة أو الاستفسار بصورة مختصرة.</li><li>أرفق إثبات الدفع أو صورة الخطأ عند الحاجة.</li><li>لا ترسل كلمة المرور أو رمز التحقق أو بيانات البطاقة السرية.</li></ul>
"""),
"faq.html": ("الأسئلة الشائعة", "HELP CENTER", "أجوبة مختصرة عن الشراء والدفع والتسليم والضمان.", """
<h2>هل أحتاج إلى إنشاء حساب؟</h2><p>لا، تقدر تتصفح وتطلب كضيف. تحتاج فقط إلى إدخال الاسم ورقم الهاتف لإكمال الطلب.</p>
<h2>كيفية الطلب؟</h2><p>اختَر المنتج، أضفه إلى السلة، راجع الكمية والمجموع، ثم اضغط إتمام الطلب واتبع الخطوات. <a href="how-to-order.html">شوف دليل الطلب بالتفصيل.</a></p>
<h2>متى أستلم المنتج؟</h2><p>بعد مراجعة الدفع وتأكيده. وقت التسليم يعتمد على نوع المنتج وآلية توفيره، لذلك راجع وصف المنتج قبل الشراء.</p>
<h2>وين ألقى رقم الطلب؟</h2><p>يظهر بعد إرسال الطلب بنجاح. احتفظ به واستخدمه عند التواصل مع الدعم.</p>
<h2>هل رفع صورة التحويل يؤكد الدفع؟</h2><p>لا. صورة الإيصال تساعد على المراجعة فقط، ويجب التحقق من وصول المبلغ قبل تأكيد الدفع.</p>
<h2>شلون أطلب مساعدة أو ضمان؟</h2><p>تواصل عبر <a href="contact.html">صفحة طرق التواصل</a> مع رقم الطلب وتفاصيل المشكلة، وراجع شروط الضمان الموضحة في وصف المنتج أو صفحة المتجر.</p>
<h2>هل USDT وTON متاحان للدفع؟</h2><p>لا، الرموز الموجودة في التذييل تعريفية فقط وليست خيارات دفع مفعّلة حالياً.</p>
"""),
"how-to-order.html": ("كيفية الطلب", "HOW TO ORDER", "أربع خطوات بسيطة من اختيار المنتج إلى استلامه.", """
<div class="info-grid"><div class="info-card"><span class="number">01</span><h3>اختَر المنتج</h3><p>تصفح الأقسام، افتح تفاصيل المنتج، وتأكد من النوع والمنصة والمدة والسعر.</p></div><div class="info-card"><span class="number">02</span><h3>أضفه إلى السلة</h3><p>حدد الكمية المطلوبة، راجع محتويات السلة والمجموع النهائي، ثم انتقل لإتمام الطلب.</p></div><div class="info-card"><span class="number">03</span><h3>أرسل بياناتك</h3><p>اكتب الاسم ورقم الهاتف، وأضف البريد أو الملاحظات إذا تحتاج. ما تحتاج تسوي حساب.</p></div><div class="info-card"><span class="number">04</span><h3>الدفع والاستلام</h3><p>اختَر وسيلة الدفع واتبع تعليماتها. أرفق إثبات التحويل إن توفر، واحتفظ برقم الطلب إلى أن تتم مراجعة الدفع والتسليم.</p></div></div>
<div class="info-note"><strong>مهم:</strong> لا تعتبر الطلب مكتملاً بمجرد إرساله. يتم التحقق من التحويل يدوياً، وبعدها تتم متابعة تجهيز وتسليم المنتج.</div>
<h2>قبل تأكيد الطلب</h2><ul><li>تأكد من اختيار المنتج الصحيح والمنصة أو المنطقة المناسبة.</li><li>راجع السعر والكمية والمجموع النهائي.</li><li>تأكد من صحة رقم هاتفك حتى نكدر نتواصل وياك.</li><li>لا تشارك أكواد التحقق أو كلمات المرور مع أي شخص.</li></ul>
<div class="info-actions"><a class="primary" href="index.html#products">ابدأ التسوق</a><a href="contact.html">تحتاج مساعدة؟</a></div>
""")
}

links = [("index.html","الرئيسية"),("about.html","من نحن"),("payment.html","طرق الدفع"),("how-to-order.html","كيفية الطلب"),("faq.html","الأسئلة الشائعة"),("contact.html","طرق التواصل")]
nav = "".join(f'<a href="{href}">{label}</a>' for href,label in links)
for filename, (title,kicker,desc,body) in pages.items():
    page = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0B1020"><meta name="description" content="{desc}"><title>{title} | KIX Store</title><link rel="icon" href="assets/kix-symbol.svg" type="image/svg+xml"><link rel="stylesheet" href="kix-brand-refresh.css?v=20261128-info1"><link rel="stylesheet" href="kix-info-pages.css?v=20261128-info1"></head><body><header class="info-header"><a class="info-brand" href="index.html"><img src="assets/kix-symbol.svg" alt="">KIX STORE</a><nav class="info-nav">{nav}</nav></header><main class="info-page"><section class="info-hero"><span class="info-kicker">{kicker}</span><h1>{title}</h1><p>{desc}</p></section><article class="info-content">{body}<div class="info-actions"><a href="index.html">العودة للمتجر</a><a class="primary" href="contact.html">تواصل ويانا</a></div></article></main><footer class="info-footer"><strong>KIX STORE</strong><nav>{nav}</nav><small>© KIX Store. جميع الحقوق محفوظة.</small></footer></body></html>'''
    (site / filename).write_text(page, encoding="utf-8")

index = site / "index.html"
html = index.read_text(encoding="utf-8")
footer = '<nav class="kix-footer-links" aria-label="روابط المتجر">' + nav + '</nav>'
if 'class="kix-footer-links"' in html:
    html = re.sub(r'<nav class="kix-footer-links"[^>]*>.*?</nav>', footer, html, count=1, flags=re.S)
elif "</footer>" in html:
    html = html.replace("</footer>", footer + "</footer>", 1)
if 'href="how-to-order.html"' not in html and 'href="payment.html"' in html:
    html = html.replace('href="payment.html">طرق الدفع</a>', 'href="payment.html">طرق الدفع</a><a href="how-to-order.html">كيفية الطلب</a>', 1)
index.write_text(html, encoding="utf-8")
print("KIX information pages refreshed: about, payment, contact, FAQ, and how-to-order.")
