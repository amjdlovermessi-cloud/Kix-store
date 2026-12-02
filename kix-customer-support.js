(() => {
  'use strict';
  if (document.getElementById('kixCustomerSupport')) return;

  const root = document.createElement('div');
  root.id = 'kixCustomerSupport';
  root.className = 'kix-support';
  root.innerHTML = `
    <section class="kix-support-panel" id="kixSupportPanel" aria-label="قنوات خدمة العملاء" hidden>
      <div class="kix-support-panel-head">
        <span class="kix-support-status" aria-hidden="true"></span>
        <div><strong>خدمة عملاء KIX</strong><small>اختَر قناة التواصل المناسبة</small></div>
        <button class="kix-support-close" type="button" aria-label="إغلاق">×</button>
      </div>
      <a class="kix-support-channel kix-support-whatsapp" href="https://wa.me/9647751689317" target="_blank" rel="noopener noreferrer">
        <span class="kix-support-channel-icon" aria-hidden="true">W</span>
        <span><strong>واتساب</strong><small>للاستفسارات ومتابعة الطلب</small></span>
        <span class="kix-support-arrow" aria-hidden="true">↗</span>
      </a>
      <a class="kix-support-channel kix-support-telegram" href="https://t.me/kixstore1" target="_blank" rel="noopener noreferrer">
        <span class="kix-support-channel-icon" aria-hidden="true">T</span>
        <span><strong>تلغرام</strong><small>راسل فريق الدعم مباشرة</small></span>
        <span class="kix-support-arrow" aria-hidden="true">↗</span>
      </a>
      <p class="kix-support-hint">إذا عندك طلب سابق، جهّز رقم الطلب حتى نساعدك أسرع.</p>
    </section>
    <button class="kix-support-trigger" type="button" aria-expanded="false" aria-controls="kixSupportPanel" aria-label="فتح خدمة العملاء">
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z"/>
        <path d="M8 12h.01M12 12h.01M16 12h.01"/>
      </svg>
      <span>خدمة العملاء</span>
    </button>`;
  document.body.appendChild(root);

  const trigger = root.querySelector('.kix-support-trigger');
  const panel = root.querySelector('.kix-support-panel');
  const close = root.querySelector('.kix-support-close');

  const setOpen = (open) => {
    panel.hidden = !open;
    trigger.setAttribute('aria-expanded', String(open));
    trigger.setAttribute('aria-label', open ? 'إغلاق خدمة العملاء' : 'فتح خدمة العملاء');
    root.classList.toggle('is-open', open);
  };
  trigger.addEventListener('click', () => setOpen(panel.hidden));
  close.addEventListener('click', () => { setOpen(false); trigger.focus(); });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !panel.hidden) { setOpen(false); trigger.focus(); }
  });
  document.addEventListener('click', (event) => {
    if (!root.contains(event.target) && !panel.hidden) setOpen(false);
  });
})();
