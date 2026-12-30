(()=>{'use strict';
const cfg=window.KIX_CONFIG||{};
const EMAIL_RE=/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/;
let client=null;
const $=(root,selectors)=>root.querySelector(selectors);
function style(){
 if(document.getElementById('kix-password-recovery-style'))return;
 const s=document.createElement('style');s.id='kix-password-recovery-style';
 s.textContent='#kix-forgot-password{display:block;margin:12px auto 0;padding:8px 12px;border:0;background:transparent;color:#ef4444;font:inherit;font-size:14px;text-decoration:underline;cursor:pointer}#kix-forgot-password:disabled{opacity:.6;cursor:wait}#kix-recovery-dialog{position:fixed;inset:0;z-index:2147483000;display:grid;place-items:center;padding:18px;background:rgba(0,0,0,.76)}#kix-recovery-dialog[hidden]{display:none}#kix-recovery-dialog .kix-recovery-card{width:min(100%,420px);padding:24px;border:1px solid rgba(255,255,255,.15);border-radius:18px;background:#111827;color:#fff;box-shadow:0 20px 70px #0008}#kix-recovery-dialog h2{margin:0 0 8px;font-size:21px}#kix-recovery-dialog p{color:#cbd5e1;line-height:1.7}#kix-recovery-dialog label{display:block;margin:12px 0}#kix-recovery-dialog input{display:block;width:100%;box-sizing:border-box;margin-top:6px;padding:12px;border:1px solid #475569;border-radius:10px;background:#0b1220;color:#fff}#kix-recovery-dialog button{padding:11px 16px;border:0;border-radius:10px;background:#ef4444;color:white;font-weight:700;cursor:pointer}#kix-recovery-dialog button:disabled{opacity:.6}#kix-recovery-status{min-height:24px;font-size:13px}';
 document.head.appendChild(s);
}
function emailField(card){
 return $(card,'input[type="email"],input[name="email"],input[autocomplete="email"],input[autocomplete="username"]');
}
function mountForgot(){
 const card=document.getElementById('loginCard');if(!card||document.getElementById('kix-forgot-password'))return;
 const form=$(card,'form')||card;
 const button=document.createElement('button');button.type='button';button.id='kix-forgot-password';button.textContent='نسيت كلمة المرور؟';
 const submit=$(form,'button[type="submit"],input[type="submit"]');
 if(submit&&submit.parentElement)submit.parentElement.insertAdjacentElement('afterend',button);else form.appendChild(button);
 button.addEventListener('click',async()=>{
  const input=emailField(card),email=(input?.value||'').trim();
  if(!EMAIL_RE.test(email)){if(input){input.focus();input.setCustomValidity('أدخل البريد الإلكتروني الصحيح أولاً.');input.reportValidity();input.addEventListener('input',()=>input.setCustomValidity(''),{once:true});}else alert('تعذر العثور على حقل البريد الإلكتروني في نموذج الدخول.');return;}
  button.disabled=true;const old=button.textContent;button.textContent='جارٍ إرسال رابط الاستعادة...';
  try{const {error}=await client.auth.resetPasswordForEmail(email,{redirectTo:window.location.origin+window.location.pathname});if(error)throw error;button.textContent='إذا كان البريد مسجلاً، سيصلك رابط الاستعادة';}
  catch(e){button.textContent=old;alert('تعذر إرسال رابط الاستعادة حالياً. حاول لاحقاً أو تواصل مع الدعم.');}
  finally{button.disabled=false;}
 });
}
function mountDialog(){
 if(document.getElementById('kix-recovery-dialog'))return;
 style();
 const wrap=document.createElement('div');wrap.id='kix-recovery-dialog';wrap.hidden=true;wrap.innerHTML='<section class="kix-recovery-card" role="dialog" aria-modal="true" aria-labelledby="kix-recovery-title"><h2 id="kix-recovery-title">تعيين كلمة مرور جديدة</h2><p>أدخل كلمة مرور جديدة لحساب مالك KIX Store.</p><form id="kix-recovery-form"><label>كلمة المرور الجديدة<input name="password" type="password" minlength="10" autocomplete="new-password" required></label><label>تأكيد كلمة المرور<input name="confirm" type="password" minlength="10" autocomplete="new-password" required></label><button type="submit">حفظ كلمة المرور</button><p id="kix-recovery-status" role="status" aria-live="polite"></p></form></section>';
 document.body.appendChild(wrap);
 const form=document.getElementById('kix-recovery-form'),status=document.getElementById('kix-recovery-status'),submit=form.querySelector('button[type="submit"]');
 form.addEventListener('submit',async e=>{
  e.preventDefault();const data=new FormData(form),password=String(data.get('password')||''),confirm=String(data.get('confirm')||'');
  if(password.length<10){status.textContent='استخدم 10 أحرف على الأقل.';return;}
  if(password!==confirm){status.textContent='كلمتا المرور غير متطابقتين.';return;}
  submit.disabled=true;status.textContent='جارٍ حفظ كلمة المرور...';
  try{const {error}=await client.auth.updateUser({password});if(error)throw error;status.textContent='تم تحديث كلمة المرور بنجاح. يمكنك الآن تسجيل الدخول.';form.reset();setTimeout(()=>{wrap.hidden=true;history.replaceState(null,'',location.pathname+location.search);},1800);}
  catch(err){status.textContent='تعذر تحديث كلمة المرور. افتح رابط الاستعادة مرة أخرى وجرّب مجدداً.';}
  finally{submit.disabled=false;}
 });
}
function init(){
 if(!window.supabase?.createClient||!cfg.supabaseUrl||!cfg.supabaseAnonKey)return;
 client=window.supabase.createClient(cfg.supabaseUrl,cfg.supabaseAnonKey);
 mountForgot();mountDialog();
 client.auth.onAuthStateChange(event=>{if(event==='PASSWORD_RECOVERY'){const d=document.getElementById('kix-recovery-dialog');if(d)d.hidden=false;}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();