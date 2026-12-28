import { createClient } from "https://esm.sh/@supabase/supabase-js@2";
const ADMIN_SECRET_ENV = "KIX_ADMIN_SECRET";

function constantTimeEqual(left: string, right: string): boolean {
  if (left.length !== right.length) return false;
  let mismatch = 0;
  for (let i = 0; i < left.length; i++) mismatch |= left.charCodeAt(i) ^ right.charCodeAt(i);
  return mismatch === 0;
}
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  const configuredAdminSecret = Deno.env.get(ADMIN_SECRET_ENV);
  if (!configuredAdminSecret || configuredAdminSecret.length < 32) {
    console.error("KIX admin secret is missing or too short in Supabase secrets.");
    return json({ error: "Service temporarily unavailable" }, 503);
  }
  const suppliedAdminSecret = req.headers.get("x-kix-admin-secret") || "";
  if (!constantTimeEqual(suppliedAdminSecret, configuredAdminSecret)) return json({ error: "Unauthorized" }, 401);
  try {
    const body = await req.json();
    const action = String(body.action || "");
    const supabaseUrl = Deno.env.get("SUPABASE_URL");
    const serviceRoleKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
    if (!supabaseUrl || !serviceRoleKey) throw new Error("Supabase server credentials are missing");
    if (action === 'verify_order_notification_signature') {
      const timestamp = String(body.timestamp || '');
      const rawBody = String(body.raw_body || '');
      const signature = String(body.signature || '').replace(/^sha256=/i, '').toLowerCase();
      if (!/^\d{13}$/.test(timestamp) || Math.abs(Date.now() - Number(timestamp)) > 5 * 60 * 1000 || rawBody.length > 8192 || !/^[a-f0-9]{64}$/.test(signature)) {
        return json({ valid: false }, 401);
      }
      const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(serviceRoleKey), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
      const signed = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(`${timestamp}.${rawBody}`));
      const expected = Array.from(new Uint8Array(signed), byte => byte.toString(16).padStart(2, '0')).join('');
      let mismatch = 0;
      for (let i = 0; i < expected.length; i++) mismatch |= expected.charCodeAt(i) ^ signature.charCodeAt(i);
      return json({ valid: mismatch === 0 });
    }

    const db = createClient(supabaseUrl, serviceRoleKey, { auth: { persistSession: false, autoRefreshToken: false } });

    if (action === "stats") {
      const [orders, products, visits, reviews] = await Promise.all([
        db.from("orders").select("id,status,total_iqd,created_at"),
        db.from("products").select("id,active"),
        db.from("store_visit_events").select("visitor_token"),
        db.from("store_reviews").select("rating").eq("approved", true)
      ]);
      if (orders.error || products.error || visits.error || reviews.error) throw orders.error || products.error || visits.error || reviews.error;
      const rows = orders.data || [];
      const completed = rows.filter((o: any) => o.status === "completed");
      const pending = rows.filter((o: any) => o.status === "pending");
      const revenue = completed.reduce((sum: number, o: any) => sum + Number(o.total_iqd || 0), 0);
      const localDate = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Baghdad", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
      const start = new Date(localDate + "T00:00:00+03:00");
      const todayRows = rows.filter((o: any) => new Date(o.created_at) >= start);
      const todayRevenue = todayRows.filter((o: any) => o.status === "completed").reduce((sum: number, o: any) => sum + Number(o.total_iqd || 0), 0);
      const activeProducts = (products.data || []).filter((p: any) => p.active).length;
      const ratings = (reviews.data || []).map((r: any) => Number(r.rating));
      const averageRating = ratings.length ? ratings.reduce((a: number, b: number) => a + b, 0) / ratings.length : null;
      return json({ action, orders_total: rows.length, completed_orders: completed.length, pending_orders: pending.length, completed_sales_iqd: revenue, today_orders: todayRows.length, today_sales_iqd: todayRevenue, products_total: (products.data || []).length, active_products: activeProducts, visit_count: (visits.data || []).length, reviews_total: ratings.length, average_rating: averageRating });
    }

    if (action === "orders") {
      const { data, error } = await db.from("orders").select("id,order_number,customer_name,phone,status,total_iqd,payment_method,created_at,notes,payment_receipt_path,order_items(product_name,quantity,unit_price_iqd)").order("created_at", { ascending: false }).limit(8);
      if (error) throw error;
      return json({ action, orders: data || [] });
    }

    if (action === "order_search") {
      const code = String(body.code || "").trim().toUpperCase();
      if (code.length < 5 || code.length > 50) return json({ error: "Invalid order code" }, 400);
      const { data, error } = await db.from("orders").select("id,order_number,customer_name,phone,customer_contact,email,status,total_iqd,payment_method,created_at,notes,payment_receipt_path,order_items(product_name,quantity,unit_price_iqd)").ilike("order_number", code).maybeSingle();
      if (error) throw error;
      return json({ action, order: data || null });
    }

    if (action === "claim_order_notification") {
      const orderId = String(body.order_id || "");
      if (!/^[0-9a-f-]{36}$/i.test(orderId)) return json({ error: "Invalid order id" }, 400);
      const { data: order, error } = await db.from("orders")
        .update({ telegram_notified_at: new Date().toISOString() })
        .eq("id", orderId).is("telegram_notified_at", null)
        .select("id,order_number,customer_name,phone,customer_contact,email,status,total_iqd,payment_method,created_at,notes,payment_receipt_path")
        .maybeSingle();
      if (error) throw error;
      if (!order) return json({ action, order: null });
      const { data: items, error: itemsError } = await db.from("order_items")
        .select("product_name,quantity,unit_price_iqd").eq("order_id", orderId);
      if (itemsError) throw itemsError;
      let receiptUrl: string | null = null;
      if (order.payment_receipt_path) {
        const { data: signed, error: signedError } = await db.storage.from("payment-receipts")
          .createSignedUrl(order.payment_receipt_path, 600);
        if (signedError) throw signedError;
        receiptUrl = signed?.signedUrl || null;
      }
      return json({ action, order: { ...order, order_items: items || [], receipt_url: receiptUrl } });
    }

    if (action === "release_order_notification") {
      const orderId = String(body.order_id || "");
      if (!/^[0-9a-f-]{36}$/i.test(orderId)) return json({ error: "Invalid order id" }, 400);
      const { error } = await db.from("orders").update({ telegram_notified_at: null }).eq("id", orderId);
      if (error) throw error;
      return json({ action, released: true });
    }

    if (action === "products") {
      const { data, error } = await db.from("products").select("id,name,price_iqd,active,supplier_product_links(supplier_cost_usd,supplier_currency,supplier)").order("name", { ascending: true }).limit(12);
      if (error) throw error;
      return json({ action, products: data || [] });
    }

    if (action === "profits") {
      const { data, error } = await db.from("order_items").select("quantity,unit_price_iqd,product_name,orders!inner(status),products(supplier_product_links(supplier_cost_usd,supplier_currency))").eq("orders.status", "completed");
      if (error) throw error;
      let revenueIqd = 0, supplierCostUsd = 0, mappedUnits = 0, unmappedUnits = 0;
      for (const item of data || []) {
        const qty = Number(item.quantity || 0);
        revenueIqd += qty * Number(item.unit_price_iqd || 0);
        const product = Array.isArray(item.products) ? item.products[0] : item.products;
        const links = product && product.supplier_product_links;
        const link = Array.isArray(links) ? links[0] : links;
        if (link && link.supplier_cost_usd !== null && link.supplier_currency === "USD") {
          supplierCostUsd += qty * Number(link.supplier_cost_usd);
          mappedUnits += qty;
        } else unmappedUnits += qty;
      }
      return json({ action, completed_items: (data || []).length, revenue_iqd: revenueIqd, supplier_cost_usd: Number(supplierCostUsd.toFixed(2)), mapped_units: mappedUnits, unmapped_units: unmappedUnits, gross_profit_iqd: null, note: "لا يمكن حساب الربح بدقة قبل اعتماد سعر تحويل USD إلى IQD، كما أن بعض المنتجات لا تملك تكلفة مورد مسجلة." });
    }
    return json({ error: "Unknown action" }, 400);
  } catch (error) {
    console.error("kix-telegram-admin error", error);
    return json({ error: "تعذر جلب بيانات المتجر حالياً." }, 500);
  }
});