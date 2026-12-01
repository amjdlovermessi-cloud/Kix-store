import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';
const cors = {'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'authorization, x-client-info, apikey, content-type','Access-Control-Allow-Methods':'GET, POST, PATCH, DELETE, OPTIONS','Content-Type':'application/json'};
const reply=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:cors});
Deno.serve(async(req)=>{
 if(req.method==='OPTIONS')return new Response('ok',{headers:cors});
 try{
  const auth=req.headers.get('Authorization')||'',token=auth.replace(/^Bearer\s+/i,'');
  if(!token||token===auth)return reply({error:'يلزم تسجيل دخول المالك.'},401);
  const url=Deno.env.get('SUPABASE_URL')!,anon=Deno.env.get('SUPABASE_ANON_KEY')!,service=Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
  const authClient=createClient(url,anon,{global:{headers:{Authorization:auth}}});
  const {data:userData,error:userError}=await authClient.auth.getUser(token);
  if(userError||!userData.user)return reply({error:'جلسة الدخول غير صالحة.'},401);
  const admin=createClient(url,service);
  const {data:profile,error:profileError}=await admin.from('profiles').select('role').eq('id',userData.user.id).maybeSingle();
  if(profileError||!['owner','admin'].includes(profile?.role||''))return reply({error:'غير مصرح لك بإدارة الأكواد.'},403);
  if(req.method==='GET'){const {data,error}=await admin.from('coupons').select('*').order('created_at',{ascending:false});if(error)throw error;return reply({coupons:data||[]});}
  const body=await req.json();
  if(req.method==='DELETE'){const id=String(body.id||'');if(!id)return reply({error:'معرّف الكود مطلوب.'},400);const {error}=await admin.from('coupons').delete().eq('id',id);if(error)throw error;return reply({success:true});}
  const code=String(body.code||'').trim().toUpperCase(),type=body.discount_type==='fixed'?'fixed':'percent',value=Number(body.discount_value),min=Number(body.min_order_iqd||0);
  const max=body.max_discount_iqd===''||body.max_discount_iqd==null?null:Number(body.max_discount_iqd),limit=body.usage_limit===''||body.usage_limit==null?null:Number(body.usage_limit);
  if(!/^[A-Z0-9_-]{3,32}$/.test(code)||!Number.isSafeInteger(value)||value<=0||(type==='percent'&&value>100)||!Number.isSafeInteger(min)||min<0||(max!==null&&(!Number.isSafeInteger(max)||max<=0))||(limit!==null&&(!Number.isSafeInteger(limit)||limit<=0)))return reply({error:'تحقق من بيانات الكوبون. النسبة يجب أن تكون بين 1 و100.'},400);
  const payload={code,discount_type:type,discount_value:value,min_order_iqd:min,max_discount_iqd:max,usage_limit:limit,active:body.active!==false,starts_at:body.starts_at||null,expires_at:body.expires_at||null};
  const {data,error}=await admin.from('coupons').upsert(payload,{onConflict:'code'}).select('*').single();if(error)throw error;return reply({coupon:data});
 }catch(e){console.error('manage-coupons:',e);return reply({error:'تعذر تنفيذ العملية.'},500);}
});