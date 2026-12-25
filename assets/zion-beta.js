/* ==========================================================================
   Zion — the "בטא" mark of a product still in development (Nov 2026).
   The same file in every Zion repo: open-tnk assets/zion-beta.js, siddur-source site/zion/zion-beta.js,
   zion-studio assets/zion-beta.js. Load it once per page (defer is fine); it needs nothing else.

   In the page:  <button type="button" class="zbeta" data-zbeta="מפתנ״ך" data-zbeta-en="Mapatanach">בטא</button>
   — a small badge beside the product's name, the way sites mark a beta. A tap opens a short note: the
   product is still in development, things change, mistakes can happen — and a way to send feedback
   (an e-mail with the product in its subject). Badges added later (built by the page's own script)
   work too: the clicks are caught on the document. The note follows the page's language (html[lang],
   or window.TNK_LANG on the Tanakh map); the badge's own word is the page's to write (or translate). The note's wording
   fits any product name, whatever its gender (סידור, מפה, …).
   The colour: --zbeta on the badge or an ancestor (default: copper).
   ========================================================================== */
(function(){
  'use strict';
  if(window.zionBeta) return;
  var MAIL = 'contact@d-zion.org';
  var T = {
    he: { title:'גרסת בטא', mail:'שליחת משוב', close:'סגירה', what:'גרסת בטא — מה זה אומר?',
          body:function(p){ return (p || 'השירות') + ' עדיין בפיתוח: דברים משתנים ומשתפרים כל הזמן, וייתכנו טעויות ותקלות. נשמח לשמוע מה מצאתם ומה חסר לכם.'; },
          subject:function(p){ return 'משוב על ' + (p || 'ציון') + ' (בטא)'; } },
    en: { title:'Beta version', mail:'Send feedback', close:'Close', what:'Beta — what does it mean?',
          body:function(p){ return (p || 'This service') + ' is still in development: things change and improve all the time, and there may be mistakes and glitches. We would love to hear what you found and what you miss.'; },
          subject:function(p){ return 'Feedback on ' + (p || 'Zion') + ' (beta)'; } }
  };
  function lang(){
    if(window.TNK_LANG === 'en') return 'en';
    return /^en/i.test(document.documentElement.getAttribute('lang') || '') ? 'en' : 'he';
  }

  var css = '.zbeta{--zb:var(--zbeta,#A8562A);display:inline-flex;align-items:center;justify-content:center;flex:none;box-sizing:border-box;'
    + 'height:19px;min-width:0;padding:0 7px;margin:0 7px;border:1px solid var(--zb);border-radius:999px;background:transparent;color:var(--zb);'
    + "font:600 11px/1 'Assistant',system-ui,-apple-system,'Segoe UI',Arial,sans-serif;letter-spacing:.03em;text-transform:none;white-space:nowrap;"
    + 'vertical-align:middle;cursor:pointer;-webkit-tap-highlight-color:transparent;position:relative;top:-.08em}'
    + '.zbeta:hover{background:color-mix(in srgb,var(--zb) 10%,transparent)}'
    + '.zbeta:focus-visible{outline:2px solid var(--zb);outline-offset:2px}'
    + '.zbeta[aria-expanded="true"]{background:var(--zb);color:#fff}'
    + ".zbeta-pop{position:fixed;z-index:2147483000;box-sizing:border-box;width:min(320px,calc(100vw - 24px));padding:14px 16px 12px;"
    + "background:#FBF8F3;color:#1E2125;border:1px solid #E3DCCF;border-radius:12px;box-shadow:0 16px 40px rgba(30,25,20,.24);"
    + "font:400 14px/1.6 'Assistant',system-ui,-apple-system,'Segoe UI',Arial,sans-serif;text-align:start}"
    + '.zbeta-pop b{display:block;font-size:15.5px;font-weight:600;margin:0 0 4px}'
    + '.zbeta-pop p{margin:0 0 10px}'
    + '.zbeta-pop a{color:#874A24;font-weight:600;text-decoration:underline;text-underline-offset:3px}'
    + '.zbeta-pop .zbx{position:absolute;top:8px;width:28px;height:28px;border:0;border-radius:50%;background:none;color:#6A6F76;font-size:18px;line-height:1;cursor:pointer}'
    + '.zbeta-pop[dir="rtl"] .zbx{left:8px}.zbeta-pop[dir="ltr"] .zbx{right:8px}.zbeta-pop[dir="rtl"] b{padding-left:26px}.zbeta-pop[dir="ltr"] b{padding-right:26px}'   /* physical: some pages set their own direction on buttons */
    + '.zbeta-pop .zbx:hover{background:rgba(0,0,0,.06)}';
  var st = document.createElement('style'); st.textContent = css; (document.head || document.documentElement).appendChild(st);

  var pop = null, owner = null;
  function close(){
    if(!pop) return;
    pop.remove(); pop = null;
    if(owner){ owner.setAttribute('aria-expanded', 'false'); owner = null; }
  }
  function open(b){
    close();
    var L = lang(), t = T[L], name = (L === 'en' ? b.getAttribute('data-zbeta-en') : null) || b.getAttribute('data-zbeta') || '';
    pop = document.createElement('div'); pop.className = 'zbeta-pop';
    pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-label', t.title);
    pop.setAttribute('dir', L === 'en' ? 'ltr' : 'rtl'); pop.lang = L; pop.setAttribute('translate', 'no');
    var esc = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); };
    pop.innerHTML = '<button type="button" class="zbx" aria-label="' + esc(t.close) + '">×</button><b>' + esc(t.title) + '</b><p>' + esc(t.body(name)) + '</p>'
      + '<a href="mailto:' + MAIL + '?subject=' + encodeURIComponent(t.subject(name)) + '">' + esc(t.mail) + '</a>';
    document.body.appendChild(pop);
    owner = b; b.setAttribute('aria-expanded', 'true');
    /* under the badge (above it when there is no room), inside the screen */
    var r = b.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight, vw = innerWidth, vh = innerHeight;
    var rtl = getComputedStyle(b).direction !== 'ltr';
    var x = rtl ? r.right - w : r.left;
    x = Math.max(12, Math.min(x, vw - w - 12));
    var y = r.bottom + 8; if(y + h > vh - 12 && r.top - h - 8 > 12) y = r.top - h - 8;
    pop.style.left = x + 'px'; pop.style.top = Math.max(12, y) + 'px';
    pop.querySelector('.zbx').addEventListener('click', function(){ var o = owner; close(); if(o) o.focus(); });
    pop.querySelector('.zbx').focus({ preventScroll:true });
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.zbeta');
    if(b){ e.preventDefault(); e.stopPropagation(); if(owner === b) close(); else open(b); return; }
    if(pop && !pop.contains(e.target)) close();
  }, true);
  document.addEventListener('keydown', function(e){ if(e.key === 'Escape' && pop){ var o = owner; close(); if(o) o.focus(); } });
  addEventListener('resize', close);
  addEventListener('scroll', function(e){ if(pop && !pop.contains(e.target)) close(); }, true);
  /* a name for screen readers, in the page's language (on badges already in the page and on later ones, when they are tapped) */
  function label(){ document.querySelectorAll('.zbeta:not([aria-label])').forEach(function(b){ b.setAttribute('aria-label', T[lang()].what); b.setAttribute('aria-haspopup', 'dialog'); b.setAttribute('aria-expanded', 'false'); }); }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', label); else label();
  window.zionBeta = { open:open, close:close, label:label };
})();
