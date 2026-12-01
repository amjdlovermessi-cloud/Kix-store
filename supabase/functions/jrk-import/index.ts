import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const BASE_URL = "https://api.jrk-ai.com/api/reseller/v1";
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Content-Type": "application/json",
};

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return Response.json({ ok: false, error: "Use POST." }, { status: 405, headers: cors });

  let db: ReturnType<typeof createClient> | null = null;
  let createdProductId: string | null = null;
  try {
    const authHeader = req.headers.get("Authorization") || "";
    const token = authHeader.replace(/^Bearer\s+/i, "");
    const url = Deno.env.get("SUPABASE_URL");
    const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
    const apiKey = Deno.env.get("JRK_API_KEY");
    if (!token || !url || !serviceKey || !apiKey) {
      return Response.json({ ok: false, error: "Server or session configuration missing." }, { status: 500, headers: cors });
    }

    db = createClient(url, serviceKey);
    const { data: authData, error: authError } = await db.auth.getUser(token);
    if (authError || !authData.user) return Response.json({ ok: false, error: "Authentication required." }, { status: 401, headers: cors });
    const { data: profile } = await db.from("profiles").select("role").eq("id", authData.user.id).maybeSingle();
    if (profile?.role !== "owner") return Response.json({ ok: false, error: "Owner access only." }, { status: 403, headers: cors });

    const body = await req.json();
    const supplierId = String(body.supplier_product_id || "");
    const name = String(body.name || "").trim().slice(0, 160);
    const description = String(body.description || "").trim().slice(0, 2000);
    const categoryId = String(body.category_id || "");
    const priceIqd = Number(body.price_iqd);
    const imageUrl = String(body.image_url || "").trim().slice(0, 1000);
    if (!/^prd_[a-f0-9]{16}$/i.test(supplierId) || name.length < 2 || !/^[0-9a-f-]{36}$/i.test(categoryId) || !Number.isSafeInteger(priceIqd) || priceIqd < 1) {
      return Response.json({ ok: false, error: "أكمل اسم المنتج والقسم وسعر البيع بالدينار بصورة صحيحة." }, { status: 400, headers: cors });
    }

    const { data: existingLink } = await db.from("supplier_product_links").select("product_id").eq("supplier_product_id", supplierId).maybeSingle();
    if (existingLink) return Response.json({ ok: false, error: "هذا المنتج مستورد مسبقاً إلى المتجر.", product_id: existingLink.product_id }, { status: 409, headers: cors });

    const [catalogResponse, categoryResult] = await Promise.all([
      fetch(`${BASE_URL}/products?offset=0&limit=100`, { headers: { Authorization: `Bearer ${apiKey}`, Accept: "application/json" } }),
      db.from("categories").select("id").eq("id", categoryId).eq("active", true).maybeSingle()
    ]);
    const catalog = await catalogResponse.json();
    if (!catalogResponse.ok) return Response.json({ ok: false, error: "تعذر التحقق من المنتج لدى المورد." }, { status: 502, headers: cors });
    const supplierProduct = (catalog.data || []).find((p: any) => p.id === supplierId);
    if (!supplierProduct) return Response.json({ ok: false, error: "المنتج غير موجود ضمن الصفحة الحالية من كتالوج المورد. حدّث القائمة وحاول." }, { status: 404, headers: cors });
    if (!categoryResult.data) return Response.json({ ok: false, error: "القسم المحدد غير صالح." }, { status: 400, headers: cors });

    const cost = Number(supplierProduct.price);
    if (!Number.isFinite(cost) || cost < 0 || supplierProduct.currency !== "USD") {
      return Response.json({ ok: false, error: "عملة أو سعر المورد غير صالح للاستيراد." }, { status: 422, headers: cors });
    }

    const isAvailable = supplierProduct.available === true;
    const { data: product, error: productError } = await db.from("products").insert({
      name,
      description,
      price_iqd: priceIqd,
      image_url: imageUrl,
      badge: isAvailable ? "Jrk AI · متوفر" : "Jrk AI · تحقق من التوفر",
      active: isAvailable,
      category_id: categoryId
    }).select("id,name,price_iqd,active").single();
    if (productError) throw productError;
    createdProductId = product.id;

    const { error: linkError } = await db.from("supplier_product_links").insert({
      product_id: product.id,
      supplier: "jrk_ai",
      supplier_product_id: supplierProduct.id,
      supplier_cost_usd: cost.toFixed(2),
      supplier_currency: "USD",
      supplier_input: supplierProduct.input || {},
      supplier_warranty_days: Number(supplierProduct.warranty_days || 0),
      supplier_availability: String(supplierProduct.availability || "unknown")
    });
    if (linkError) throw linkError;

    return Response.json({
      ok: true,
      product,
      supplier: { id: supplierProduct.id, price: supplierProduct.price, currency: supplierProduct.currency, availability: supplierProduct.availability },
      published: isAvailable,
      note: isAvailable ? "Product imported and activated." : "Product imported as inactive draft because supplier availability is not confirmed."
    }, { headers: cors });
  } catch (error) {
    if (db && createdProductId) await db.from("products").delete().eq("id", createdProductId);
    console.error("jrk-import:", error);
    return Response.json({ ok: false, error: error instanceof Error ? error.message : "Unexpected error." }, { status: 500, headers: cors });
  }
});