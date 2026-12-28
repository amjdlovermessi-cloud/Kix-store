import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const cors = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Content-Type': 'application/json'
};

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: cors });
}

async function hashClientIp(ip: string, secret: string): Promise<string> {
  const encoder = new TextEncoder();
  const key = await crypto.subtle.importKey('raw', encoder.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const signature = await crypto.subtle.sign('HMAC', key, encoder.encode(ip));
  return Array.from(new Uint8Array(signature), byte => byte.toString(16).padStart(2, '0')).join('');
}

async function releaseCoupon(client: any, code: string) {
  const { error } = await client.rpc('release_coupon', { p_code: code });
  if (error) console.error('Failed to release coupon reservation:', error.message);
}

async function hmacSha256Hex(secret: string, message: string): Promise<string> {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const signature = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(message));
  return Array.from(new Uint8Array(signature), byte => byte.toString(16).padStart(2, '0')).join('');
}

async function deleteOrderForRollback(client: any, orderId: string): Promise<boolean> {
  const { error } = await client.from('orders').delete().eq('id', orderId);
  if (error) {
    console.error('Could not roll back incomplete order:', error.message);
    return false;
  }
  return true;
}

Deno.serve(async (req) => {
  let adminClient: any = null;
  let reservedCoupon: string | null = null;
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405);

  try {
    const contentLength = Number(req.headers.get('content-length') || 0);
    if (contentLength > 7 * 1024 * 1024) return json({ error: 'حجم الطلب أكبر من المسموح.' }, 413);

    const rawIp = req.headers.get('cf-connecting-ip')
      || req.headers.get('x-real-ip')
      || req.headers.get('x-forwarded-for')?.split(',')[0]?.trim();

    if (!rawIp) return json({ error: 'تعذر التحقق من مصدر الطلب. حاول بعد قليل.' }, 503);

    const supabaseUrl = Deno.env.get('SUPABASE_URL');
    const serviceRoleKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');
    if (!supabaseUrl || !serviceRoleKey) throw new Error('Server configuration is incomplete.');

    const supabase = createClient(supabaseUrl, serviceRoleKey);
    adminClient = supabase;
    const ipHash = await hashClientIp(rawIp, serviceRoleKey);
    const { data: allowed, error: rateError } = await supabase.rpc('consume_order_rate_limit', {
      p_key_hash: ipHash,
      p_max_requests: 8,
      p_window_seconds: 600
    });

    if (rateError) {
      console.error('Rate limit check failed:', rateError.message);
      return json({ error: 'تعذر التحقق من الطلب حالياً. حاول بعد قليل.' }, 503);
    }
    if (allowed !== true) return json({ error: 'وصلت إلى الحد المؤقت للطلبات. انتظر 10 دقائق ثم حاول مجدداً.' }, 429);

    // Optional customer account: only associate an order with a user after validating the bearer token.
    // Guest checkout remains available when there is no valid signed-in customer session.
    let customerId: string | null = null;
    const authorization = req.headers.get('authorization') || '';
    const accessToken = authorization.replace(/^Bearer\s+/i, '');
    if (accessToken) {
      const { data: authData, error: authError } = await supabase.auth.getUser(accessToken);
      if (!authError && authData.user && !authData.user.is_anonymous) {
        customerId = authData.user.id;
      }
    }

    const body = await req.json();
    // Honeypot field: legitimate storefront clients leave this empty.
    if (String(body.website || '').trim()) return json({ error: 'تعذر تسجيل الطلب.' }, 400);

    const name = String(body.customer_name || '').trim();
    const phone = String(body.phone || '').trim();
    const customerContact = String(body.customer_contact || '').trim().slice(0, 120);
    const email = String(body.email || '').trim();
    const notes = String(body.notes || '').trim().slice(0, 1000);
    const payment = String(body.payment_method || '');
    const items = Array.isArray(body.items) ? body.items : [];

    if (name.length < 2 || name.length > 100 || phone.length < 7 || phone.length > 30) {
      return json({ error: 'يرجى إدخال الاسم ورقم الهاتف بصورة صحيحة.' }, 400);
    }
    if (email.length > 254 || (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email))) {
      return json({ error: 'البريد الإلكتروني غير صحيح.' }, 400);
    }
    if (!['asiacell', 'superqi', 'dizly', 'asiacell_card'].includes(payment)) {
      return json({ error: 'طريقة الدفع غير معتمدة.' }, 400);
    }
    const receiptMime = String(body.receipt_mime || '');
    const receiptData = String(body.receipt_data || '');
    if (payment === 'asiacell_card' && (!receiptData || !['image/jpeg','image/png','image/webp'].includes(receiptMime))) {
      return json({ error: 'أرفق صورة قسيمة التحويل لإكمال الطلب.' }, 400);
    }
    if (receiptData && (receiptData.length > 7 * 1024 * 1024 || !['image/jpeg','image/png','image/webp'].includes(receiptMime))) {
      return json({ error: 'ملف القسيمة غير صالح أو حجمه أكبر من المسموح.' }, 400);
    }
    let receiptBytes: Uint8Array | null = null;
    if (receiptData) {
      try {
        const binary = atob(receiptData);
        receiptBytes = new Uint8Array(binary.length);
        for (let i = 0; i < binary.length; i++) receiptBytes[i] = binary.charCodeAt(i);
      } catch {
        return json({ error: 'ملف القسيمة غير صالح.' }, 400);
      }
      if (receiptBytes.byteLength > 5 * 1024 * 1024) return json({ error: 'حجم صورة القسيمة أكبر من 5 ميغابايت.' }, 400);
    }
    if (!items.length || items.length > 30) {
      return json({ error: 'السلة فارغة أو تحتوي على عدد كبير من المنتجات.' }, 400);
    }

    const quantities = new Map<string, number>();
    for (const item of items) {
      const id = String(item.product_id || '');
      const qty = Number(item.quantity);
      if (!/^[0-9a-f-]{36}$/i.test(id) || !Number.isInteger(qty) || qty < 1 || qty > 20) {
        return json({ error: 'بيانات أحد المنتجات غير صحيحة.' }, 400);
      }
      const nextQty = (quantities.get(id) || 0) + qty;
      if (nextQty > 20) return json({ error: 'الكمية الإجمالية للمنتج الواحد لا يمكن أن تتجاوز 20.' }, 400);
      quantities.set(id, nextQty);
    }

    const ids = [...quantities.keys()];
    const { data: products, error: pErr } = await supabase
      .from('products')
      .select('id,name,price_iqd,active')
      .in('id', ids);

    if (pErr) throw pErr;
    if (!products || products.length !== ids.length || products.some(p => !p.active)) {
      return json({ error: 'أحد المنتجات لم يعد متوفراً. حدّث السلة وحاول مجدداً.' }, 400);
    }

    const rows = products.map(p => ({
      product_id: p.id,
      product_name: p.name,
      quantity: quantities.get(p.id)!,
      unit_price_iqd: Number(p.price_iqd)
    }));
    const total = rows.reduce((sum, row) => sum + row.quantity * row.unit_price_iqd, 0);
    if (!Number.isSafeInteger(total) || total <= 0) return json({ error: 'تعذر حساب قيمة الطلب.' }, 400);

    // The browser coupon check is only a preview. Reserve and recalculate it against
    // product prices read from the database, using the atomic database RPC.
    const couponCode = String(body.coupon_code || '').trim().toUpperCase();
    if (couponCode && !/^[A-Z0-9_-]{3,32}$/.test(couponCode)) {
      return json({ error: 'كود الخصم غير صالح.' }, 400);
    }
    let discount = 0;
    if (couponCode) {
      const { data: reservation, error: couponError } = await supabase.rpc('reserve_coupon', {
        p_code: couponCode,
        p_subtotal_iqd: total
      });
      if (couponError) {
        console.error('Coupon reservation failed:', couponError.message);
        return json({ error: 'تعذر تطبيق كود الخصم حالياً. حاول مجدداً.' }, 503);
      }
      if (!reservation || reservation.valid !== true) {
        return json({ error: reservation?.message || 'كود الخصم غير صالح أو منتهي أو وصل حد الاستخدام.' }, 400);
      }
      reservedCoupon = couponCode;
      discount = Number(reservation.discount_iqd);
      if (!Number.isSafeInteger(discount) || discount < 0 || discount > total) {
        throw new Error('Invalid discount returned by reserve_coupon.');
      }
    }
    const finalTotal = total - discount;

    const suffix = crypto.randomUUID().replaceAll('-', '').slice(0, 7).toUpperCase();
    const orderNumber = `KIX-${new Date().toISOString().slice(2, 10).replaceAll('-', '')}-${suffix}`;
    const { data: order, error: oErr } = await supabase
      .from('orders')
      .insert({
        order_number: orderNumber,
        customer_id: customerId,
        customer_name: name,
        phone,
        customer_contact: customerContact,
        email,
        notes,
        payment_method: payment,
        subtotal_iqd: total,
        coupon_code: couponCode || null,
        discount_iqd: discount,
        total_iqd: finalTotal,
        status: 'pending'
      })
      .select('id,order_number,total_iqd,status')
      .single();

    if (oErr) throw oErr;

    const { error: iErr } = await supabase.from('order_items').insert(
      rows.map(row => ({ ...row, order_id: order.id }))
    );
    if (iErr) {
      if (!await deleteOrderForRollback(supabase, order.id)) reservedCoupon = null;
      throw iErr;
    }

    if (receiptData && receiptBytes) {
      const ext = receiptMime === 'image/jpeg' ? 'jpg' : receiptMime === 'image/png' ? 'png' : 'webp';
      const receiptPath = order.id + '/' + crypto.randomUUID() + '.' + ext;
      const { error: uploadError } = await supabase.storage.from('payment-receipts').upload(receiptPath, receiptBytes, { contentType: receiptMime, upsert: false });
      if (uploadError) {
        if (!await deleteOrderForRollback(supabase, order.id)) reservedCoupon = null;
        throw uploadError;
      }
      const { error: receiptUpdateError } = await supabase.from('orders').update({ payment_receipt_path: receiptPath }).eq('id', order.id);
      if (receiptUpdateError) {
        if (!await deleteOrderForRollback(supabase, order.id)) reservedCoupon = null;
        else await supabase.storage.from('payment-receipts').remove([receiptPath]);
        throw receiptUpdateError;
      }
    }

    // Coupon reservation becomes a consumed usage only after the order and receipt are persisted.
    reservedCoupon = null;

    // Notify the private KIX Telegram bot after the order and any receipt are safely stored.
    // Notification failure must not undo a valid customer order.
    try {
      const notificationBody = JSON.stringify({ order_id: order.id });
      const notificationTimestamp = Date.now().toString();
      const notificationSignature = await hmacSha256Hex(serviceRoleKey, `${notificationTimestamp}.${notificationBody}`);
      const notifyController = new AbortController();
      const notifyTimeout = setTimeout(() => notifyController.abort(), 4000);
      try {
        const notifyResponse = await fetch('https://ai-assistant-telegram-4i2z.vercel.app/api/kix-order-notification', {
          method: 'POST',
          headers: {
            'content-type': 'application/json',
            'x-kix-timestamp': notificationTimestamp,
            'x-kix-signature': `sha256=${notificationSignature}`
          },
          body: notificationBody,
          signal: notifyController.signal
        });
        if (!notifyResponse.ok) console.error('Telegram order notification returned', notifyResponse.status);
      } finally {
        clearTimeout(notifyTimeout);
      }
    } catch (notifyError) {
      console.error('Telegram order notification failed:', notifyError);
    }

    return json({ order });
  } catch (err) {
    if (adminClient && reservedCoupon) {
      await releaseCoupon(adminClient, reservedCoupon);
      reservedCoupon = null;
    }
    console.error('create-order failed:', err);
    return json({ error: err instanceof Error ? err.message : 'تعذر تسجيل الطلب.' }, 500);
  }
});
