import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';
const cors = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Content-Type': 'application/json'
};
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: cors });
Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  if (req.method !== 'POST') return reply({ error: 'Method not allowed' }, 405);
  try {
    const { code, subtotal_iqd } = await req.json();
    const normalized = String(code || '').trim().toUpperCase();
    const subtotal = Number(subtotal_iqd);
    if (!/^[A-Z0-9_-]{3,32}$/.test(normalized) || !Number.isSafeInteger(subtotal) || subtotal <= 0) {
      return reply({ error: 'أدخل كود خصم صحيحاً وتأكد من قيمة السلة.' }, 400);
    }
    const client = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);
    const { data: coupon, error } = await client.from('coupons')
      .select('code,discount_type,discount_value,min_order_iqd,max_discount_iqd,starts_at,expires_at,usage_limit,usage_count,active')
      .eq('code', normalized).maybeSingle();
    if (error) throw error;
    const now = Date.now();
    if (!coupon || !coupon.active || (coupon.starts_at && new Date(coupon.starts_at).getTime() > now) ||
        (coupon.expires_at && new Date(coupon.expires_at).getTime() <= now) ||
        (coupon.usage_limit !== null && coupon.usage_count >= coupon.usage_limit)) {
      return reply({ error: 'كود الخصم غير صالح أو منتهي أو وصل حد الاستخدام.' }, 400);
    }
    if (subtotal < Number(coupon.min_order_iqd)) return reply({ error: 'قيمة السلة أقل من الحد الأدنى لهذا الكود.' }, 400);
    let discount = coupon.discount_type === 'percent'
      ? Math.floor(subtotal * Number(coupon.discount_value) / 100)
      : Number(coupon.discount_value);
    if (coupon.max_discount_iqd !== null) discount = Math.min(discount, Number(coupon.max_discount_iqd));
    discount = Math.min(Math.max(discount, 0), subtotal);
    return reply({ valid: true, code: normalized, discount_iqd: discount, subtotal_iqd: subtotal, total_iqd: subtotal - discount });
  } catch (e) {
    console.error('validate-coupon:', e);
    return reply({ error: 'تعذر التحقق من الكود حالياً.' }, 500);
  }
});