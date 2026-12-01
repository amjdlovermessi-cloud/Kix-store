import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const BASE_URL = "https://api.jrk-ai.com/api/reseller/v1";
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Content-Type": "application/json",
};

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "GET") return Response.json({ ok: false, error: "Use GET." }, { status: 405, headers: cors });

  try {
    const authHeader = req.headers.get("Authorization") || "";
    const token = authHeader.replace(/^Bearer\s+/i, "");
    const url = Deno.env.get("SUPABASE_URL");
    const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
    const apiKey = Deno.env.get("JRK_API_KEY");
    if (!token || !url || !serviceKey || !apiKey) {
      return Response.json({ ok: false, error: "Server or session configuration missing." }, { status: 500, headers: cors });
    }

    const db = createClient(url, serviceKey);
    const { data: authData, error: authError } = await db.auth.getUser(token);
    if (authError || !authData.user) return Response.json({ ok: false, error: "Authentication required." }, { status: 401, headers: cors });

    const { data: profile } = await db.from("profiles").select("role").eq("id", authData.user.id).maybeSingle();
    if (profile?.role !== "owner") return Response.json({ ok: false, error: "Owner access only." }, { status: 403, headers: cors });

    const params = new URL(req.url).searchParams;
    const offset = Math.max(0, Math.floor(Number(params.get("offset") || 0)));
    const limit = Math.min(100, Math.max(1, Math.floor(Number(params.get("limit") || 50))));
    const headers = { Authorization: `Bearer ${apiKey}`, Accept: "application/json" };

    const [meResponse, productsResponse, categoriesResult] = await Promise.all([
      fetch(`${BASE_URL}/me`, { headers }),
      fetch(`${BASE_URL}/products?offset=${offset}&limit=${limit}`, { headers }),
      db.from("categories").select("id,slug,name").eq("active", true).order("sort_order"),
    ]);

    const parse = async (r: Response) => {
      const raw = await r.text();
      try { return JSON.parse(raw); } catch { return { message: raw.slice(0, 500) }; }
    };
    const me = await parse(meResponse);
    const products = await parse(productsResponse);
    if (!meResponse.ok || !productsResponse.ok) {
      return Response.json({ ok: false, error: "Jrk AI returned an error.", me_status: meResponse.status, products_status: productsResponse.status, details: products }, { status: 502, headers: cors });
    }
    if (categoriesResult.error) throw categoriesResult.error;

    return Response.json({
      ok: true,
      me,
      products,
      categories: categoriesResult.data || [],
      read_only: true,
      note: "Catalog and wallet read only. No supplier orders or purchases are created."
    }, { headers: cors });
  } catch (error) {
    console.error("jrk-catalog:", error);
    return Response.json({ ok: false, error: error instanceof Error ? error.message : "Unexpected error." }, { status: 500, headers: cors });
  }
});