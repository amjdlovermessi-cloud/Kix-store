(()=>{'use strict';
const cfg=window.KIX_CONFIG||{};
const $=s=>document.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=n=>{const v=Number(n||0);return localStorage.getItem("kix-display-currency")==="USD"?"$"+(v/1520).toFixed(2):new Intl.NumberFormat("ar-IQ").format(v)+" د.ع"};
const id=new URLSearchParams(location.search).get("id");
let product=null,all=[];
function toast(m){const t=$("#kixDetailToast");if(!t)return;t.textContent=m;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),2200)}
function image(src){return src||"assets/products/fc-27.webp"}
function readCart(){try{return JSON.parse(localStorage.getItem("kix-cart")||"[]")}catch(e){return []}}
function updateQtyUI(){
 if(!product)return;
 const x=readCart().find(x=>String(x.id)===String(product.id)),qty=x?Number(x.qty)||0:0;
 const q=$("#kixQtyValue"),total=$("#kixQtyTotal"),minus=$("#kixQtyMinus");
 if(q)q.textContent=qty;
 if(total)total.textContent=fmt(Number(product.price_iqd||0)*qty);
 if(minus)minus.disabled=qty===0;
}
function writeCart(cart){localStorage.setItem("kix-cart",JSON.stringify(cart));updateQtyUI()}
function changeQty(delta){
 let cart=readCart(),x=cart.find(x=>String(x.id)===String(product.id)),qty=x?Number(x.qty)||0:0;
 const next=Math.max(0,Math.min(20,qty+delta));
 if(next===qty)return;
 if(next===0)cart=cart.filter(x=>String(x.id)!==String(product.id));
 else if(x)x.qty=next;
 else cart.push({id:product.id,qty:next});
 writeCart(cart);
 toast(next?"تم تحديث عدد النسخ":"تم حذف المنتج من السلة");
}
function setSeoMeta(key,value,property=false){const attr=property?'property':'name';let node=document.querySelector('meta['+attr+'="'+key+'"]');if(!node){node=document.createElement('meta');node.setAttribute(attr,key);document.head.append(node)}node.setAttribute('content',value)}
function updateProductSeo(p,cat){
 const title=p.name+' | KIX Store';
 const description=String(p.description||'اشترِ '+p.name+' من KIX Store، متجر المنتجات الرقمية في العراق.').replace(/\\s+/g,' ').slice(0,300);
 const canonical=location.origin+location.pathname+'?id='+encodeURIComponent(p.id);
 const imageUrl=new URL(image(p.image_url),location.href).href;
 document.title=title;
 setSeoMeta('description',description);
 setSeoMeta('og:type','product',true);setSeoMeta('og:site_name','KIX Store',true);
 setSeoMeta('og:title',title,true);setSeoMeta('og:description',description,true);
 setSeoMeta('og:url',canonical,true);setSeoMeta('og:image',imageUrl,true);
 setSeoMeta('twitter:card','summary_large_image');setSeoMeta('twitter:title',title);
 setSeoMeta('twitter:description',description);setSeoMeta('twitter:image',imageUrl);
 let link=document.querySelector('link[rel="canonical"]');
 if(!link){link=document.createElement('link');link.rel='canonical';document.head.append(link)}
 link.href=canonical;
 const schema={ '@context':'https://schema.org','@type':'Product',name:p.name,description:description,image:[imageUrl],sku:String(p.id),category:cat?.name||undefined,offers:{'@type':'Offer',price:Number(p.price_iqd||0),priceCurrency:'IQD',availability:'https://schema.org/InStock',url:canonical}};
 let script=document.getElementById('kixProductStructuredData');
 if(!script){script=document.createElement('script');script.id='kixProductStructuredData';script.type='application/ld+json';document.head.append(script)}
 script.textContent=JSON.stringify(schema);
}
function render(p,cats){
 product=p;
 const cat=cats.find(c=>String(c.id)===String(p.category_id));
 updateProductSeo(p,cat);
 const el=$("#kixDetailContent");
 el.innerHTML='<article class="kix-detail-card"><div class="kix-detail-image"><img src="'+esc(image(p.image_url))+'" alt="'+esc(p.name)+'">'+(p.badge?'<span class="product-badge">'+esc(p.badge)+'</span>':'')+'</div><div class="kix-detail-info"><span class="eyebrow">KIX DIGITAL STORE'+(cat?' · '+esc(cat.name):'')+'</span><h1>'+esc(p.name)+'</h1><div class="kix-detail-price">'+fmt(p.price_iqd)+'</div><div class="kix-detail-description">'+esc(p.description||'منتج رقمي من Kix Store. راجع التفاصيل قبل إتمام الطلب.')+'</div><div class="kix-detail-facts"><div><b>التسليم</b><span>رقمي بعد تأكيد الطلب والدفع</span></div><div><b>الدعم</b><span>متاح عبر واتساب وتلغرام</span></div><div><b>ملاحظة</b><span>يمكنك كتابة المنصة أو المنطقة أو أي تفاصيل مطلوبة في ملاحظات الطلب</span></div></div><div class="kix-quantity-box"><span class="kix-quantity-label">عدد النسخ</span><div class="kix-quantity-control"><button type="button" id="kixQtyMinus" aria-label="تقليل عدد النسخ">−</button><strong id="kixQtyValue">0</strong><button type="button" id="kixQtyPlus" aria-label="زيادة عدد النسخ">+</button></div><div class="kix-quantity-total">الإجمالي: <strong id="kixQtyTotal">0 د.ع</strong></div><small>اختر العدد المطلوب، وستُحدّث السلة تلقائياً.</small></div><a class="kix-detail-contact" href="index.html#contact">تحتاج مساعدة قبل الشراء؟ تواصل معنا</a></div></article>';
 $("#kixQtyMinus").onclick=()=>changeQty(-1);
 $("#kixQtyPlus").onclick=()=>changeQty(1);
 updateQtyUI();
 const related=all.filter(x=>String(x.id)!==String(p.id)&&String(x.category_id)===String(p.category_id)).slice(0,4);
 const extra=all.filter(x=>String(x.id)!==String(p.id)&&String(x.category_id)!==String(p.category_id)).slice(0,Math.max(0,4-related.length));
 const list=related.concat(extra).slice(0,4);
 if(list.length){
  $("#kixRelatedSection").hidden=false;
  $("#kixRelatedGrid").innerHTML=list.map(x=>'<article class="product-card"><a class="kix-related-link" href="product-detail.html?id='+encodeURIComponent(x.id)+'"><div class="product-image"><img loading="lazy" src="'+esc(image(x.image_url))+'" alt="'+esc(x.name)+'"></div><div class="product-info"><h3>'+esc(x.name)+'</h3><p>'+esc(x.description||'منتج رقمي من Kix Store')+'</p><div class="product-bottom"><span class="price">'+fmt(x.price_iqd)+'</span><span class="kix-related-open">التفاصيل ←</span></div></div></a></article>').join("");
 }
}
async function start(){
 $("#kixDetailYear").textContent=new Date().getFullYear();
 if(!id){$("#kixDetailContent").textContent="رابط المنتج غير مكتمل.";return}
 if(!window.supabase||!cfg.supabaseUrl||!cfg.supabaseAnonKey){$("#kixDetailContent").textContent="تعذر الاتصال بالمتجر حالياً.";return}
 const sb=window.supabase.createClient(cfg.supabaseUrl,cfg.supabaseAnonKey);
 const results=await Promise.all([
  sb.from("products").select("*").eq("id",id).eq("active",true).maybeSingle(),
  sb.from("products").select("*").eq("active",true).order("sort_order").limit(100),
  sb.from("categories").select("id,name")
 ]);
 const pr=results[0],allr=results[1],cr=results[2];
 if(pr.error||!pr.data){$("#kixDetailContent").textContent="هذا المنتج غير متاح حالياً أو تم إيقافه.";return}
 all=allr.data||[];render(pr.data,cr.data||[]);
}
window.addEventListener("kix-currency-changed",()=>{if(product){const price=$("#kixDetailContent .kix-detail-price");if(price)price.textContent=fmt(product.price_iqd);updateQtyUI();}});
document.addEventListener("DOMContentLoaded",start);
})();