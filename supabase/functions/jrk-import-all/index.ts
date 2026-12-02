import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const BASE_URL = "https://api.jrk-ai.com/api/reseller/v1";
const IQD_PER_USD = 1552;
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Content-Type": "application/json",
};

function margin(price: number) {
  if (price < 5) return 3;
  if (price <= 20) return 2;
  return 3;
}
function categorySlug(p: any): string {
  const text = [p.category?.key, p.category?.name, p.category_key, p.category_name, p.name, p.description]
    .filter(Boolean).join(" ").toLowerCase();
  if (/playstation\s*plus|ps\s*plus|psn\s*plus/.test(text)) return "ps-plus";
  if (/ps5|playstation|\bps\s*5\b/.test(text)) return "ps5";
  if (/xbox|game\s*pass/.test(text)) return "xbox";
  if (/steam|pc\s*game|\bpc\b/.test(text)) return "steam";
  if (/\bfc\s*\d+|fifa|ea\s*sports/.test(text)) return "fc";
  if (/call\s*of\s*duty|\bcod\b/.test(text)) return "call-of-duty";
  if (/pubg/.test(text)) return "pubg";
  if (/fortnite/.test(text)) return "fortnite";
  if (/free\s*fire/.test(text)) return "free-fire";
  if (/mobile\s*legends/.test(text)) return "mobile-legends";
  if (/gta|grand\s*theft/.test(text)) return "gta";
  if (/red\s*dead/.test(text)) return "red-dead";
  if (/marvel\s*rivals/.test(text)) return "marvel-rivals";
  if (/vpn|proxy/.test(text)) return "vpn-tools";
  if (/chatgpt|openai|ai\s*tool|artificial intelligence/.test(text)) return "ai-tools";
  if (/canva|adobe|design|editing|video editor/.test(text)) return "design-tools";
  if (/office|microsoft 365|productivity|notion/.test(text)) return "productivity-tools";
  if (/netflix|spotify|youtube|iptv|disney|streaming/.test(text)) return "entertainment";
  if (/subscription|اشتراك/.test(text)) return "subscriptions";
  return "subscriptions";
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return Response.json({ ok: false, error: "Use POST." }, { status: 405, headers: cors });
  try {
    const token = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
    const url = Deno.env.get("SUPABASE_URL");
    const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
    const apiKey = Deno.env.get("JRK_API_KEY");
    if (!token || !url || !serviceKey || !apiKey) return Response.json({ ok: false, error: "Server or session configuration missing." }, { status: 500, headers: cors });

    const db = createClient(url, serviceKey);
    const { data: authData, error: authError } = await db.auth.getUser(token);
    if (authError || !authData.user) return Response.json({ ok: false, error: "Authentication required." }, { status: 401, headers: cors });
    const { data: profile } = await db.from("profiles").select("role").eq("id", authData.user.id).maybeSingle();
    if (profile?.role !== "owner") return Response.json({ ok: false, error: "Owner access only." }, { status: 403, headers: cors });

    const { data: categories, error: categoryError } = await db.from("categories").select("id,slug,name").eq("active", true);
    if (categoryError) throw categoryError;
    const categoryMap = new Map((categories || []).map((c: any) => [c.slug, c.id]));
    const defaultCategory = categoryMap.get("subscriptions");
    if (!defaultCategory) throw new Error("قسم الاشتراكات غير موجود أو غير مفعل.");

    const { data: existing } = await db.from("supplier_product_links").select("supplier_product_id").eq("supplier", "jrk_ai");
    const known = new Set((existing || []).map((x: any) => x.supplier_product_id));
    const summary = { fetched: 0, imported: 0, active: 0, drafts: 0, skipped_existing: 0, invalid: 0, errors: [] as string[] };
    const headers = { Authorization: `Bearer ${apiKey}`, Accept: "application/json" };
    const limit = 50;
    for (let offset = 0, page = 0; page < 100; offset += limit, page++) {
      const response = await fetch(`${BASE_URL}/products?offset=${offset}&limit=${limit}`, { headers });
      const raw = await response.text();
      let payload: any;
      try { payload = JSON.parse(raw); } catch { throw new Error("Jrk AI returned invalid JSON: " + raw.slice(0, 160)); }
      if (!response.ok) throw new Error("Jrk AI products request failed (" + response.status + ").");
      const rows = Array.isArray(payload.data) ? payload.data : [];
      summary.fetched += rows.length;
      if (!rows.length) break;

      for (const p of rows) {
        const supplierId = String(p.id || "");
        const cost = Number(p.price);
        if (!supplierId || !Number.isFinite(cost) || cost < 0 || p.currency !== "USD") {
          summary.invalid++;
          continue;
        }
        if (known.has(supplierId)) { summary.skipped_existing++; continue; }

        const slug = categorySlug(p);
        const categoryId = categoryMap.get(slug) || defaultCategory;
        const retailIqd = Math.round((cost + margin(cost)) * IQD_PER_USD);
        const available = p.available === true;
        const productRow = {
          name: String(p.name || "منتج رقمي").slice(0, 160),
          description: String(p.description || "").slice(0, 2000),
          price_iqd: retailIqd,
          image_url: "",
          badge: available ? "متوفر لدى المورد" : "تحقق من التوفر",
          active: available,
          category_id: categoryId
        };
        const { data: product, error: productError } = await db.from("products").insert(productRow).select("id").single();
        if (productError || !product) {
          summary.errors.push(String(p.name || supplierId) + ": " + (productError?.message || "product insert failed"));
          continue;
        }
        const { error: linkError } = await db.from("supplier_product_links").insert({
          product_id: product.id,
          supplier: "jrk_ai",
          supplier_product_id: supplierId,
          supplier_cost_usd: cost.toFixed(2),
          supplier_currency: "USD",
          supplier_input: p.input || {},
          supplier_warranty_days: Number(p.warranty_days || 0),
          supplier_availability: String(p.availability || (available ? "available" : "unknown"))
        });
        if (linkError) {
          await db.from("products").delete().eq("id", product.id);
          summary.errors.push(String(p.name || supplierId) + ": " + linkError.message);
          continue;
        }
        known.add(supplierId);
        summary.imported++;
        if (available) summary.active++; else summary.drafts++;
      }
      if (rows.length < limit) break;
    }
    return Response.json({
      ok: true,
      summary,
      pricing: { exchange_rate_iqd_per_usd: IQD_PER_USD, margin_rules_usd: [{ below: 5, add: 3 }, { from: 5, through: 20, add: 2 }, { above: 20, add: 3 }] },
      note: "No supplier purchases were made. Unavailable or unconfirmed items were imported as inactive drafts."
    }, { headers: cors });
  } catch (error) {
    console.error("jrk-import-all:", error);
    return Response.json({ ok: false, error: error instanceof Error ? error.message : "Unexpected error." }, { status: 500, headers: cors });
  }
});