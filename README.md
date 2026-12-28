# Kix Store

متجر Kix Store مستقل بواجهة GitHub Pages وخلفية Supabase.

## تحديث حماية الطلبات

يتضمن هذا التحديث:
- تحديد معدل إنشاء الطلبات إلى 8 محاولات لكل عنوان IP خلال 10 دقائق.
- تخزين بصمة HMAC لعنوان IP بدلاً من تخزين عنوان IP نفسه.
- حقل honeypot مخفي لالتقاط بعض الطلبات الآلية.
- تحديد حجم الطلب والتحقق من البريد الإلكتروني والكميات المجمعة.

### خطوات التفعيل المطلوبة في Supabase

1. افتح مشروع Supabase ثم SQL Editor.
2. نفّذ كامل الملف `security/order-rate-limit.sql` مرة واحدة.
3. انشر الدالة المحدّثة من جذر المستودع بعد ربط Supabase CLI بالمشروع:

```bash
supabase link --project-ref xtewgkfwivdonaaozbkc
supabase functions deploy create-order --no-verify-jwt
```

الدالة تستخدم `SUPABASE_SERVICE_ROLE_KEY` من بيئة Supabase على الخادم فقط. لا تضع هذا المفتاح في GitHub أو ملفات الواجهة.

### النشر

كل دفع إلى فرع `main` يشغّل GitHub Actions لنشر GitHub Pages. خطوة النشر تطبق تعديل honeypot على ملفات الموقع المستخرجة من ZIP.

## الروابط

- المتجر: https://kix-store.iq/
- لوحة الإدارة: https://kix-store.iq/owner.html


## Customer experience additions (redesign branch)

- Optional customer accounts using Supabase Auth email/password; browsing and guest checkout remain available.
- Signed-in customers can view purchase count, purchased units, spend, membership age, and their order history.
- Daily visit tracking attributes registered visits to the account and keeps guest visits anonymous.
- Owner-only Top dashboards rank registered visitors, buyers, spenders, and best-selling products.
- Owner-managed announcement ticker messages, enabled state, and movement speed.

The additive database migration is applied to the connected Supabase project. The storefront UI is added by the GitHub Pages deployment patch and remains isolated on `redesign-foundation` until reviewed and merged.


## Storefront publishing

The commerce experience patch is applied after the customer suite during GitHub Pages deployment. Its asset source files live at the repository root.


## Official domain

The intended canonical storefront domain is https://kix-store.iq/. GitHub Pages deployment writes `kix-store.iq` to the published `CNAME` file. Domain registration and DNS activation must be completed with an accredited Iraqi `.iq` registrar before the custom domain becomes reachable.


## KIX Telegram admin secret

The Edge Function `kix-telegram-admin` reads its private access secret only from the Supabase Edge Function environment variable `KIX_ADMIN_SECRET`. Set a newly generated random value of at least 32 characters with Supabase CLI or the Supabase Dashboard before deploying this function. Configure the sending service to use the exact same new value in its server-side environment and send it in the `x-kix-admin-secret` header. Never place this value in browser code, Git, logs, or chat. The old source-embedded value must be treated as compromised and must not be reused. Until both sides are configured with the new value, the admin function intentionally returns HTTP 503 when the secret is missing.
