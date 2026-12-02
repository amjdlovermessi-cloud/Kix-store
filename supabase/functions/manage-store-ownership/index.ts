import { createClient } from "npm:@supabase/supabase-js@2";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });
const emailOk = (v: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "طريقة الطلب غير مدعومة." }, 405);

  try {
    const url = Deno.env.get("SUPABASE_URL")!;
    const anonKey = Deno.env.get("SUPABASE_ANON_KEY")!;
    const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
    const authHeader = req.headers.get("Authorization") || "";
    const token = authHeader.replace(/^Bearer\s+/i, "");
    if (!token || token === authHeader) return json({ error: "يلزم تسجيل الدخول." }, 401);

    const callerClient = createClient(url, anonKey, { auth: { persistSession: false, autoRefreshToken: false } });
    const { data: callerData, error: callerError } = await callerClient.auth.getUser(token);
    if (callerError || !callerData.user?.email) return json({ error: "جلسة الدخول غير صالحة." }, 401);

    const admin = createClient(url, serviceKey, { auth: { persistSession: false, autoRefreshToken: false } });
    const callerId = callerData.user.id;
    const callerEmail = callerData.user.email.toLowerCase();
    const { data: profile, error: profileError } = await admin.from("profiles").select("role").eq("id", callerId).maybeSingle();
    if (profileError || profile?.role !== "owner") return json({ error: "نقل الملكية متاح للمالك الحالي فقط." }, 403);

    const body = await req.json().catch(() => ({}));
    const action = String(body.action || "");
    const oldEmail = String(body.old_email || "").trim().toLowerCase();
    const newEmail = String(body.new_email || "").trim().toLowerCase();
    if (!emailOk(oldEmail) || !emailOk(newEmail) || oldEmail === newEmail) {
      return json({ error: "تأكد من صحة البريدين وأنهما مختلفان." }, 400);
    }
    if (oldEmail !== callerEmail) return json({ error: "البريد القديم يجب أن يطابق بريد حساب المالك المسجل حالياً." }, 400);

    const findUser = async (email: string) => {
      for (let page = 1; page <= 10; page++) {
        const { data, error } = await admin.auth.admin.listUsers({ page, perPage: 1000 });
        if (error) throw error;
        const found = data.users.find((u) => (u.email || "").toLowerCase() === email);
        if (found) return found;
        if (data.users.length < 1000) break;
      }
      return null;
    };

    if (action === "start") {
      const target = await findUser(newEmail);
      if (!target) return json({ error: "يجب أن ينشئ المالك الجديد حساباً في المتجر بهذا البريد أولاً." }, 404);
      if (target.id === callerId) return json({ error: "البريد الجديد يعود إلى حساب المالك الحالي." }, 400);
      const { data: targetProfile, error: targetProfileError } = await admin.from("profiles").select("role").eq("id", target.id).maybeSingle();
      if (targetProfileError) throw targetProfileError;
      if (!targetProfile || targetProfile.role === "owner") return json({ error: "الحساب الجديد غير صالح أو يملك المتجر بالفعل." }, 409);

      for (const email of [oldEmail, newEmail]) {
        const otpClient = createClient(url, anonKey, { auth: { persistSession: false, autoRefreshToken: false } });
        const { error } = await otpClient.auth.signInWithOtp({
          email,
          options: { shouldCreateUser: false, emailRedirectTo: "https://kixstore.fluxcast.dev/owner.html" },
        });
        if (error) throw error;
      }
      return json({ success: true, message: "أرسلنا رمز تحقق منفصلاً إلى البريدين. لا تكمل النقل إلا بعد استلام الرمزين." });
    }

    if (action === "complete") {
      const oldCode = String(body.old_code || "").trim();
      const newCode = String(body.new_code || "").trim();
      if (!/^\d{6,8}$/.test(oldCode) || !/^\d{6,8}$/.test(newCode)) {
        return json({ error: "أدخل رمزي التحقق كما وصلا إلى البريدين." }, 400);
      }
      const oldOtpClient = createClient(url, anonKey, { auth: { persistSession: false, autoRefreshToken: false } });
      const newOtpClient = createClient(url, anonKey, { auth: { persistSession: false, autoRefreshToken: false } });
      const [{ data: oldVerified, error: oldError }, { data: newVerified, error: newError }] = await Promise.all([
        oldOtpClient.auth.verifyOtp({ email: oldEmail, token: oldCode, type: "email" }),
        newOtpClient.auth.verifyOtp({ email: newEmail, token: newCode, type: "email" }),
      ]);
      if (oldError || oldVerified.user?.id !== callerId) return json({ error: "رمز البريد القديم غير صحيح أو لا يخص المالك الحالي." }, 400);
      if (newError || !newVerified.user?.id || newVerified.user.email?.toLowerCase() !== newEmail) {
        return json({ error: "رمز البريد الجديد غير صحيح أو لا يخص الحساب المستلم." }, 400);
      }
      const { error: transferError } = await admin.rpc("transfer_store_ownership", {
        p_old_owner_id: callerId,
        p_new_owner_id: newVerified.user.id,
      });
      if (transferError) throw transferError;
      return json({ success: true, message: "تم نقل ملكية المتجر بنجاح. انتهت صلاحيات المالك السابق وأصبح البريد الجديد هو المالك." });
    }

    return json({ error: "العملية غير معروفة." }, 400);
  } catch (error) {
    console.error("manage-store-ownership:", error);
    return json({ error: error instanceof Error ? error.message : "حدث خطأ غير متوقع." }, 400);
  }
});
