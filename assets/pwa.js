/* התקנה כאפליקציה: רישום sw.js, וכפתור ״התקנה כאפליקציה״ (כל אלמנט עם data-install) —
   באנדרואיד/כרום פותח את חלון ההתקנה של הדפדפן; באייפון מסביר: שיתוף ← ״הוספה למסך הבית״. מוסתר כשכבר מותקן. */
(function () {
  if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let ev = null;
  const btns = () => document.querySelectorAll('[data-install]');
  const show = on => btns().forEach(b => b.hidden = !on);
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); ev = e; show(true); });
  addEventListener('appinstalled', () => { ev = null; show(false); });
  document.addEventListener('DOMContentLoaded', () => {
    if (standalone) return show(false);
    if (ios) show(true);
    btns().forEach(b => b.addEventListener('click', async () => {
      if (ev) { ev.prompt(); const r = await ev.userChoice; if (r.outcome === 'accepted') show(false); ev = null; return; }
      const tip = b.nextElementSibling && b.nextElementSibling.matches('[data-install-tip]') ? b.nextElementSibling : null;
      if (tip) tip.hidden = !tip.hidden;
    }));
  });
})();
