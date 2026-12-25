/* מפתלמוד — service worker: מאפשר התקנה כאפליקציה (manifest.webmanifest) ושימוש בלי רשת במה שכבר נטען.
   רשת קודם, תמיד: כל קובץ שנטען בהצלחה נשמר במטמון, והמטמון משמש רק כשאין רשת — כך כל דחיפה ל-main מגיעה מיד.
   לא נשמרים: דף הסיסמה (401) ושום תשובה שאינה 200, הפניות, כתובות /__ של השער, וקבצים מאתרים אחרים. */
const CACHE = 'mytalmud-v4-mapatalmud';
const SHELL = ['/map', '/', '/assets/talmud.css', '/assets/meta.js', '/assets/favicon.svg', '/assets/logo/logo.svg', '/assets/logo/logo-vertical.svg', '/manifest.webmanifest'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(SHELL.map(u =>
    fetch(u, { credentials: 'same-origin' }).then(r => r.ok && !r.redirected && c.put(u, r)).catch(() => {})))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin || url.pathname.startsWith('/__') || req.headers.has('range')) return;
  e.respondWith(fetch(req).then(r => {
    if (r.status === 200 && r.type === 'basic' && !r.redirected) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return r;
  }).catch(() => caches.match(req, { ignoreSearch: req.mode === 'navigate' }).then(m => m ||
    (req.mode === 'navigate' ? caches.match('/map') : undefined) ||
    new Response('אין חיבור לרשת', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } }))));
});
