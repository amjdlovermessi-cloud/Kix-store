/* KIX original hero enhancement; defensive, non-destructive DOM integration */
(() => {
  const mount = () => {
    if (document.querySelector('.kix-7le-hero')) return;
    const candidates = [
      '[data-products]', '#products', '#products-container', '.products-grid',
      '.product-grid', '.products-container', '.store-products', '[class*="products-grid"]',
      '[class*="product-list"]', 'main'
    ];
    let target = null;
    for (const selector of candidates) {
      const node = document.querySelector(selector);
      if (node && node.children.length) { target = node; break; }
    }
    if (!target) return;
    const hero = document.createElement('section');
    hero.className = 'kix-7le-hero';
    hero.setAttribute('aria-label','KIX Store');
    hero.innerHTML = `
      <span class="kix-7le-eyebrow">KIX STORE <span aria-hidden="true">✦</span> عالمك الرقمي بمكان واحد</span>
      <h1 class="kix-7le-title">كل احتياجاتك الرقمية،<br><span>بخطوات أبسط.</span></h1>
      <p class="kix-7le-copy">اكتشف اشتراكاتك وبطاقاتك الرقمية وخدمات الألعاب في تجربة تسوّق واضحة وسريعة، مصممة حتى تشتري براحة وثقة.</p>
      <div class="kix-7le-actions">
        <a class="kix-7le-cta" href="#products">تسوّق المنتجات</a>
        <a class="kix-7le-cta secondary" href="#categories">استكشف الأقسام</a>
      </div>
      <div class="kix-7le-trust"><span>طلب سهل وسريع</span><span>خيارات رقمية متنوعة</span><span>دعم ومتابعة للطلبات</span></div>`;
    target.parentNode.insertBefore(hero, target);
    const products = document.querySelector('#products, [data-products], .products-grid, .product-grid, .products-container, .store-products');
    if (products && !products.id) products.id = 'products';
    const categories = document.querySelector('#categories, .categories, [data-categories]');
    if (categories && !categories.id) categories.id = 'categories';
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount, {once:true});
  else mount();
  window.addEventListener('load', mount, {once:true});
})();
