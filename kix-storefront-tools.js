(()=>{'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>Array.from(r.querySelectorAll(s));
function visibleCards(){const grid=$('#productGrid');if(!grid)return[];return $$('.product-card',grid).filter(card=>!card.hidden&&card.getAttribute('aria-hidden')!=='true'&&getComputedStyle(card).display!=='none')}
function setupCatalogTools(){
 const filters=$('.filters'),grid=$('#productGrid');if(!filters||!grid)return;
 let tools=$('#kixCatalogTools');
 if(!tools){tools=document.createElement('div');tools.id='kixCatalogTools';tools.className='kix-catalog-tools';tools.innerHTML='<span class="kix-results-count" id="kixResultsCount" role="status" aria-live="polite"></span><button class="kix-clear-filters" id="kixClearFilters" type="button">مسح البحث والتصفية</button>';filters.insertAdjacentElement('afterend',tools)}
 const count=$('#kixResultsCount'),clear=$('#kixClearFilters');
 const update=()=>{const total=$$('.product-card',grid).length,shown=visibleCards().length;if(count)count.textContent='عرض '+shown+' من '+total+' منتج';if(clear){const search=$('#productSearch'),category=$('#categoryFilter');clear.disabled=!(search?.value||'').trim()&&(!category||category.value==='all'||category.value==='');}};
 if(clear&&!clear.dataset.bound){clear.dataset.bound='1';clear.addEventListener('click',()=>{const search=$('#productSearch'),category=$('#categoryFilter');if(search){search.value='';search.dispatchEvent(new Event('input',{bubbles:true}))}if(category){category.value='all';category.dispatchEvent(new Event('change',{bubbles:true}))}update();search?.focus()})}
 if(!grid.dataset.kixCountObserver){grid.dataset.kixCountObserver='1';new MutationObserver(update).observe(grid,{childList:true,subtree:true,attributes:true,attributeFilter:['style','hidden','aria-hidden']})}
 const search=$('#productSearch'),category=$('#categoryFilter');[search,category].filter(Boolean).forEach(el=>{if(!el.dataset.kixCountBound){el.dataset.kixCountBound='1';el.addEventListener('input',update);el.addEventListener('change',update)}});
 update();
}
function setupBackTop(){
 if($('#kixBackTop'))return;
 const b=document.createElement('button');b.id='kixBackTop';b.className='kix-back-top';b.type='button';b.textContent='↑';b.setAttribute('aria-label','العودة إلى أعلى الصفحة');document.body.append(b);
 b.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}));
 const update=()=>b.classList.toggle('is-visible',window.scrollY>480);
 window.addEventListener('scroll',update,{passive:true});update();
}
function init(){setupCatalogTools();setupBackTop();const search=$('#productSearch');if(search)search.setAttribute('aria-label','ابحث عن المنتجات بالاسم أو الوصف');const category=$('#categoryFilter');if(category)category.setAttribute('aria-label','تصفية المنتجات حسب القسم')}
document.addEventListener('DOMContentLoaded',init);if(document.readyState!=='loading')init();
})();