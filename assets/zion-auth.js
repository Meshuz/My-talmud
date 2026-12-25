/* zion-auth.js — shared accounts for the Zion sites (open-tnk, zion-studio, siddur).
   Identical copy in each repo. Needs zion-db.js loaded first.

   Drop in:  <script src="assets/zion-db.js"></script>
             <script src="assets/zion-auth.js" defer
                     data-site="open-tnk"                         ← open-tnk | zion-studio | siddur
                     data-sync="key1 key2"                        ← localStorage keys to keep in the account
                     data-host=".masthead .nav"></script>         ← where the avatar icon goes: "a,b" = fallbacks,
                                                                     "a;b" = one icon in each; "none" = no icon

   SIGN-IN: email + password (sign up confirms the address once by email; works in an
   installed app / the app's WebView, where this screen opens first), or an email link; the page also accepts a 6-digit code once the
   email template includes {{ .Token }} (needs custom SMTP in Supabase). The code is
   what makes it work inside an installed web app / future app, where an email link
   would open in the browser instead of the app.
   Google is built but hidden (GOOGLE below).
   One account across all sites, and one sign-in: on *.d-zion.org the session is kept in a cookie on
   .d-zion.org (chunked, see cookieStore), so signing in on one Zion site signs you in on all of them.
   Elsewhere (preview URLs, the app) it stays in localStorage.

   SYNC: the keys in data-sync are what the page already saves on the device
   (notes, marks, progress, preferences). While signed in, every change is also
   saved to the account (table user_data). Device and account are merged item by item (merge3):
   the last value both agreed on is kept per key (zion-sync-base), so an item added or removed on one
   device is added/removed in the account without undoing the other device's changes; only an item changed
   on both sides goes to the newer change. If anything arrived, the page reloads once to read it.
   A device keeps whose data it holds (__owner): data left by another account is never merged into yours.
   Signing out removes the synced data from this device (it stays in the account).

   The Supabase library is vendored (vendor/supabase.js next to this file),
   not loaded from a CDN, and is fetched only after the page has loaded.

   THE AVATAR + PERSONAL AREA ("האזור האישי"): the same everywhere — a person icon (the initial once
   signed in) opens one sheet with: my services (what each Zion service knows: where you stopped,
   chapters read, bookmarks — this site from the device, the others from the account), personal
   settings (display name → profiles; plus the page's own settings via zionAuth.settings), account.

   UPDATES + WHERE THEY CAME FROM (29.11.2026): the sign-up forms carry an unticked "send me updates" box (consent is never
   assumed — the Israeli anti-spam law and plain manners); it and the first ?ref= / utm_source the visitor arrived with
   (localStorage zion-ref, e.g. ?ref=li / wa / mail) go into the new user's metadata → profiles.updates_ok / heard_from
   (private.handle_new_user). The box can be changed later in the personal area (only shown once the column exists).

   API:  zionAuth.user / onChange(fn) / open({step:'signup'|'pw'|'email'}) / avatar() → a new icon button / settings = {label, open()} / client  */
(function(){
  const GOOGLE = false;                          // flip to true once Google is set up in Supabase

  const me   = document.currentScript;
  const LIB  = me.src ? new URL('vendor/supabase.js', me.src).href : null;   // inlined in the app: the library is inlined before it
  const SITE = me.dataset.site || location.hostname;
  const KEYS = (me.dataset.sync || '').split(/\s+/).filter(Boolean);
  const HOST = me.dataset.host || '.masthead .nav, .masthead .wrap, .masthead';
  /* where the visitor came from — the first ?ref= (or utm_source) they arrived with, kept for the sign-up.
     On *.d-zion.org also in a cookie on .d-zion.org, so ?ref=li on d-zion.org still counts when they sign up on mytnk. */
  const REF = (() => { try{
    const ok = r => r && /^[\w.\-]{1,60}$/.test(r);
    const q = new URLSearchParams(location.search), r = (q.get('ref') || q.get('utm_source') || '').trim();
    const ck = (document.cookie.match(/(?:^|;\s*)zion-ref=([\w.\-]{1,60})/) || [])[1] || '';
    let cur = ck || localStorage.getItem('zion-ref') || '';
    if(!ok(cur) && ok(r)) cur = r;
    if(ok(cur)){
      localStorage.setItem('zion-ref', cur);
      if(/(^|\.)d-zion\.org$/.test(location.hostname) && !ck) document.cookie = 'zion-ref=' + cur + ';domain=.d-zion.org;path=/;max-age=7776000;SameSite=Lax;Secure';
    }
    return ok(cur) ? cur : '';
  }catch(e){ return ''; } })();

  const HE = {
    signIn:'התחברות', account:'החשבון שלי', google:'המשך עם Google', or:'או במייל',
    email:'כתובת מייל', send:'שלחו לי קישור', sending:'שולח…',
    sent:'נשלח! פתחו את המייל ולחצו על הקישור להתחברות.', haveCode:'קיבלתם קוד במייל? הקלידו אותו כאן', failed:'לא הצלחנו כרגע. נסו שוב בעוד רגע.',
    code:'הקוד מהמייל', enter:'כניסה', badCode:'הקוד לא נכון או שפג תוקפו.', other:'למייל אחר',
    signedAs:'מחובר/ת בתור', signOut:'התנתקות', close:'סגירה',
    notSaved:'התנתקת, אבל חלק מהשינויים האחרונים עוד לא הגיעו לחשבון (אין חיבור?), ולכן הם נשארו במכשיר הזה.',
    privacy:'מדיניות הפרטיות', terms:'תנאי השימוש', export:'הורדת הנתונים שלי', exporting:'מכין…',
    del:'מחיקת החשבון', delAsk:'למחוק את החשבון ואת כל מה ששמור בו (הערות, סימונים, התקדמות, פרופיל)? אי אפשר לבטל. הנתונים במכשיר הזה יימחקו גם הם.',
    delDone:'החשבון נמחק.',
    saved:'ההערות, הסימונים וההתקדמות שלך נשמרים בחשבון.',
    password:'סיסמה', newPassword:'סיסמה חדשה (8 תווים לפחות)', usePw:'כניסה עם סיסמה', useLink:'כניסה בלי סיסמה — קישור במייל',
    updates:'אשמח לקבל מדי פעם מייל על מה שחדש בציון (אפשר להפסיק בכל רגע)', updatesShort:'עדכונים במייל על מה שחדש',
    signup:'יצירת חשבון', toSignup:'אין לכם חשבון? יצירת חשבון עם סיסמה', toSignin:'יש לכם חשבון? כניסה',
    forgot:'שכחתי סיסמה', badPw:'המייל או הסיסמה לא נכונים.', unconfirmed:'צריך קודם לאשר את המייל — חפשו את מייל האישור ולחצו על הקישור.',
    confirmSent:'כמעט! שלחנו מייל אישור. לחצו על הקישור שבו פעם אחת, ואז היכנסו כאן עם הסיסמה.',
    exists:'כבר יש חשבון עם המייל הזה — היכנסו, או לחצו "שכחתי סיסמה".', weak:'הסיסמה קצרה או נפוצה מדי (8 תווים לפחות).',
    resetSent:'שלחנו מייל לאיפוס הסיסמה. לחצו על הקישור, ותוכלו לבחור סיסמה חדשה.', needEmail:'הקלידו קודם את כתובת המייל.',
    setPw:'הגדרת סיסמה', setPwNote:'עם סיסמה אפשר להיכנס גם מהאפליקציה המותקנת.', save:'שמירה', pwSaved:'הסיסמה נשמרה.',
    note:'חשבון אחד לכל השירותים של ציון — התנ״ך, הסידור והחנות.',
    area:'האזור האישי', myServices:'השירותים שלי', here:'כאן', personal:'התאמות אישיות', namePh:'השם שלך (גלוי לחברי החבורה ובקישורי שיתוף)', nameSaved:'נשמר.',
    hereSettings:'הגדרות בשירות הזה', svcCont:'ממשיכים:', svcNone:'עוד לא התחלתם', svcStore:'הזמנות, ספרים ומוצרים',
    svcTnk:'{c} פרקים נקראו · {m} ציונים', svcSid:'{m} סימניות', svcSignIn:'התחברו כדי לראות כאן גם מה שעשיתם בשירותים האחרים ובמכשירים אחרים.'
  };
  const EN = {
    signIn:'Sign in', account:'My account', google:'Continue with Google', or:'or by email',
    email:'Email address', send:'Send me a link', sending:'Sending…',
    sent:'Sent! Open the email and tap the sign-in link.', haveCode:'Got a code in the email? Type it here', failed:"That didn't work. Try again in a moment.",
    code:'Code from the email', enter:'Sign in', badCode:'That code is wrong or has expired.', other:'Use another email',
    signedAs:'Signed in as', signOut:'Sign out', close:'Close',
    notSaved:'You are signed out, but some recent changes had not reached your account yet (offline?), so they stay on this device.',
    privacy:'Privacy policy', terms:'Terms of use', export:'Download my data', exporting:'Preparing…',
    del:'Delete my account', delAsk:'Delete your account and everything saved in it (notes, marks, progress, profile)? This cannot be undone. The data on this device is removed too.',
    delDone:'Your account was deleted.',
    saved:'Your notes, marks and progress are saved to your account.',
    password:'Password', newPassword:'New password (8+ characters)', usePw:'Sign in with a password', useLink:'Sign in without a password — email link',
    updates:'Send me an occasional email about what is new at Zion (stop any time)', updatesShort:'Email updates about what is new',
    signup:'Create account', toSignup:'No account? Create one with a password', toSignin:'Have an account? Sign in',
    forgot:'Forgot password', badPw:'Wrong email or password.', unconfirmed:'Please confirm your email first — open the confirmation email and tap its link.',
    confirmSent:'Almost there! We sent a confirmation email. Tap its link once, then sign in here with your password.',
    exists:'There is already an account with this email — sign in, or tap "Forgot password".', weak:'That password is too short or too common (8+ characters).',
    resetSent:'We sent a password-reset email. Tap its link to choose a new password.', needEmail:'Type your email address first.',
    setPw:'Set a password', setPwNote:'With a password you can also sign in from the installed app.', save:'Save', pwSaved:'Password saved.',
    note:'One account for every Zion service — Tanakh, Siddur and the store.',
    area:'My Zion', myServices:'My services', here:'here', personal:'Personal settings', namePh:'Your name (seen by your groups and on shared links)', nameSaved:'Saved.',
    hereSettings:'Settings for this service', svcCont:'Continue:', svcNone:'Not started yet', svcStore:'Orders, books and products',
    svcTnk:'{c} chapters read · {m} bookmarks', svcSid:'{m} bookmarks', svcSignIn:'Sign in to also see what you did in the other services and on other devices.'
  };
  let he = true, T = HE;
  const lang = () => { he = !(document.documentElement.lang || 'he').startsWith('en'); T = he ? HE : EN; };
  lang();

  const listeners = [];
  const api = window.zionAuth = {
    user:null, client:null,
    onChange(fn){ listeners.push(fn); try{ fn(api.user); }catch(e){} },
    settings:null,                                // a page may set {label, open()} → a button in the area
    open(o){ notice = ''; if(o && o.step && !api.user && /^(signup|pw|email)$/.test(o.step)) step = o.step; paint(); theme(); dlg.showModal(); loadArea(); }
  };
  const emit = u => { api.user = u; paint(); listeners.forEach(fn => { try{ fn(u); }catch(e){} }); };

  /* ================= device storage hooks (for sync) ================= */
  const LS = (() => { try{ return window.localStorage; }catch(e){ return null; } })();
  const SP = window.Storage && Storage.prototype;
  const rawSet = SP ? SP.setItem : null, rawRemove = SP ? SP.removeItem : null;
  const STAMPS = 'zion-sync-stamps';             // {key: last change on this device (ms), __user, __owner}
  const BASE = 'zion-sync-base';                 // {key: the value device and account last agreed on} — the merge ancestor
  const readStamps = () => { try{ return JSON.parse(LS.getItem(STAMPS)) || {}; }catch(e){ return {}; } };
  const writeStamps = s => { try{ rawSet.call(LS, STAMPS, JSON.stringify(s)); }catch(e){} };
  const readBase = () => { try{ return JSON.parse(LS.getItem(BASE)) || {}; }catch(e){ return {}; } };
  const writeBase = b => { try{ rawSet.call(LS, BASE, JSON.stringify(b)); }catch(e){ console.warn('zion-auth: no room for the sync base', e); } };
  let reloadPending = false;
  const reloadSoon = () => {                     // new data from another device: reload when it will not interrupt
    if(document.hidden) return location.reload();
    if(reloadPending) return; reloadPending = true;
    document.addEventListener('visibilitychange', () => { if(document.hidden) location.reload(); });
  };
  const dirty = new Set();
  let pushTimer = null;

  if(LS && KEYS.length && SP){
    const touched = k => {
      const s = readStamps(); s[k] = Date.now(); writeStamps(s);
      dirty.add(k);
      if(api.user){ clearTimeout(pushTimer); pushTimer = setTimeout(push, 1500); }
    };
    SP.setItem = function(k, v){ rawSet.call(this, k, v); if(this === LS && KEYS.includes(k)) touched(k); };
    SP.removeItem = function(k){ rawRemove.call(this, k); if(this === LS && KEYS.includes(k)) touched(k); };
    document.addEventListener('visibilitychange', () => { if(document.hidden && dirty.size && api.user) push(); });
  }

  /* save this device's changes; if the account changed meanwhile (another device), merge first */
  async function push(){
    const c = api.client, u = api.user;
    if(!c || !u || !dirty.size) return;
    const keys = [...dirty]; dirty.clear();
    const s = readStamps(), base = readBase(), rows = [], gone = [];
    let arrived = false;
    try{
      const { data, error } = await c.from('user_data').select('key,value,updated_at').eq('user_id', u.id).eq('site', SITE).in('key', keys);
      if(error) throw error;
      const remote = {}; data.forEach(r => remote[r.key] = r);
      keys.forEach(k => {
        let v = LS.getItem(k);
        const r = remote[k], b = base[k];
        if(r && r.value !== (b == null ? null : b) && r.value !== v){         // the account moved on since we last agreed
          const m = merge3(b, v, r.value, (s[k] || 0) >= Date.parse(r.updated_at));
          if(m !== v){ if(m == null) rawRemove.call(LS, k); else rawSet.call(LS, k, m); v = m; arrived = true; }
        }
        if(v == null) gone.push(k);
        else rows.push({ user_id:u.id, site:SITE, key:k, value:v, updated_at:new Date(s[k] || Date.now()).toISOString() });
        if(v == null) delete base[k]; else base[k] = v;
      });
      if(rows.length){ const { error } = await c.from('user_data').upsert(rows, { onConflict:'user_id,site,key' }); if(error) throw error; }
      if(gone.length){ const { error } = await c.from('user_data').delete().eq('user_id', u.id).eq('site', SITE).in('key', gone); if(error) throw error; }
      writeBase(base);
      if(arrived) reloadSoon();
    }catch(e){ console.error('zion-auth sync', e); keys.forEach(k => dirty.add(k)); }
  }

  /* three-way merge of two stored values (strings, null = absent) against their last common value.
     objects: per field, recursively — a field changed on one side only takes that change; changed on both → newer side.
     arrays: union of items, minus items the other side removed since the common value.
     anything else (or unparsable): the newer side. localNewer = this device's change is the newer one. */
  function merge3(baseStr, localStr, remoteStr, localNewer){
    if(localStr === remoteStr) return localStr;
    if(baseStr != null && localStr === baseStr) return remoteStr;
    if(baseStr != null && remoteStr === baseStr) return localStr;
    if(localStr == null || remoteStr == null) return localNewer ? localStr : remoteStr;
    let l, r, b;
    try{ l = JSON.parse(localStr); r = JSON.parse(remoteStr); b = baseStr == null ? undefined : JSON.parse(baseStr); }
    catch(e){ return localNewer ? localStr : remoteStr; }
    const out = mergeVal(b, l, r, localNewer);
    return out === undefined ? null : JSON.stringify(out);
  }
  const J = x => JSON.stringify(x);
  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function mergeVal(b, l, r, localNewer){
    if(J(l) === J(r)) return l;
    if(b === undefined && l === undefined) return r;                    // added on one side only
    if(b === undefined && r === undefined) return l;
    if(b !== undefined && J(l) === J(b)) return r;
    if(b !== undefined && J(r) === J(b)) return l;
    /* a flat record (only plain values, e.g. {slug,c,v}) changed on both sides is one unit: the newer side whole,
       never a mix like the slug of one and the chapter of the other */
    const flat = o => Object.values(o).every(v => v === null || typeof v !== 'object');
    if(isObj(l) && isObj(r) && flat(l) && flat(r)){
      // reaching here, both sides changed it: one unit, unless there is no common value and the keys don't overlap
      const clash = b !== undefined || Object.keys(l).some(k => k in r && l[k] !== r[k]);
      if(clash) return localNewer ? l : r;
    }
    if(isObj(l) && isObj(r)){
      const bo = isObj(b) ? b : {}, out = {};
      new Set([...Object.keys(r), ...Object.keys(l)]).forEach(k => {
        const v = mergeVal(bo[k], l[k], r[k], localNewer);
        if(v !== undefined) out[k] = v;
      });
      return out;
    }
    if(Array.isArray(l) && Array.isArray(r)){
      const bs = new Set((Array.isArray(b) ? b : []).map(J)), ls = new Set(l.map(J)), rs = new Set(r.map(J));
      const seen = new Set(), out = [];
      r.concat(l).forEach(x => {
        const j = J(x);
        if(seen.has(j)) return; seen.add(j);
        if(bs.has(j) && !(ls.has(j) && rs.has(j))) return;                 // removed on one side
        out.push(x);
      });
      return out;
    }
    return localNewer ? l : r;
  }
  api._merge3 = merge3;                            // for tests (tools/ci/zion-auth.test.mjs)

  async function pull(){
    const c = api.client, u = api.user;
    if(!c || !u || !KEYS.length || !LS) return;
    const { data, error } = await c.from('user_data').select('key,value,updated_at').eq('site', SITE).in('key', KEYS);
    if(error){ console.error('zion-auth sync', error); return; }
    const remote = {}; data.forEach(r => remote[r.key] = r);
    const s = readStamps(), base = readBase();
    const firstHere = s.__user !== u.id;          // this device has not synced with this account since it signed in
    const foreign = !!s.__owner && s.__owner !== u.id;   // the data on this device belongs to another account
    let arrived = false;
    KEYS.forEach(k => {
      const r = remote[k], lv = LS.getItem(k), rv = r ? r.value : null;
      const rs = r ? Date.parse(r.updated_at) : 0;
      if(foreign){                                // never merge someone else's notes into this account
        if(rv == null){ if(lv != null){ rawRemove.call(LS, k); arrived = true; } delete base[k]; }
        else { if(lv !== rv){ rawSet.call(LS, k, rv); arrived = true; } base[k] = rv; s[k] = rs; }
        return;
      }
      if(lv === rv){ if(rv == null) delete base[k]; else base[k] = rv; s[k] = rs || s[k]; return; }
      const b = firstHere ? null : (base[k] == null ? null : base[k]);
      const m = merge3(b, lv, rv, !firstHere && (s[k] || 0) > rs);
      if(m !== lv){ if(m == null) rawRemove.call(LS, k); else rawSet.call(LS, k, m); arrived = true; }
      if(rv == null) delete base[k]; else base[k] = rv;
      if(m !== rv){ dirty.add(k); s[k] = Date.now(); } else s[k] = rs;
    });
    s.__user = u.id; s.__owner = u.id; writeStamps(s); writeBase(base);
    await push();
    if(arrived) location.reload();                // the page reads its storage at start-up
  }

  /* ================= UI: the avatar icon + the Zion personal area ================= */
  /* the Zion services shown in the personal area. key = what that service saves (and syncs); url = the service's app
     (every Zion site: /app = the app, /map = the map) */
  const SVCS = [
    { site:'open-tnk', key:'tnk-read-v2', color:'#7f9a7c', letter:'ת', name:{he:'מפתנ״ך', en:'Mapatanach'}, url:'https://mytnk.d-zion.org/app' },
    { site:'siddur', key:'sz-app4', color:'#3f6688', letter:'ש', name:{he:'סידור שיר ציון', en:'Shir Zion Siddur'}, url:'https://mysiddur.d-zion.org/app' },
    { site:'zion-studio', key:null, color:'#b9603f', letter:'צ', name:{he:'ציון · חנות', en:'Zion · Store'}, url:'https://d-zion.org/store' }
  ];
  const BOOKS = {"genesis":"בראשית","exodus":"שמות","leviticus":"ויקרא","numbers":"במדבר","deuteronomy":"דברים","joshua":"יהושע","judges":"שופטים","i_samuel":"שמואל א","ii_samuel":"שמואל ב","i_kings":"מלכים א","ii_kings":"מלכים ב","isaiah":"ישעיהו","jeremiah":"ירמיהו","ezekiel":"יחזקאל","hosea":"הושע","joel":"יואל","amos":"עמוס","obadiah":"עובדיה","jonah":"יונה","micah":"מיכה","nahum":"נחום","habakkuk":"חבקוק","zephaniah":"צפניה","haggai":"חגי","zechariah":"זכריה","malachi":"מלאכי","psalms":"תהילים","proverbs":"משלי","job":"איוב","song_of_songs":"שיר השירים","ruth":"רות","lamentations":"איכה","ecclesiastes":"קהלת","esther":"אסתר","daniel":"דניאל","ezra":"עזרא","nehemiah":"נחמיה","i_chronicles":"דברי הימים א","ii_chronicles":"דברי הימים ב"};
  const hebNum = n => { const o='״אבגדהוזחט', t=' יכלמנסעפצ'; let s=''; if(n>=100){ s+='קרשת'[Math.floor(n/100)-1]; n%=100; }
    if(n===15) return s+'טו'; if(n===16) return s+'טז'; return (s + (n>=10?t[Math.floor(n/10)]:'') + (n%10?o[n%10]:'')).trim(); };
  let remote = {}, profile = null;                 // other services' saved state (signed in) · the profile row

  const PERSON = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="8.5" r="3.6"/><path d="M5 20c.9-3.6 3.7-5.6 7-5.6s6.1 2 7 5.6"/></svg>';

  const css = `
  .za-av{flex:none;width:34px;height:34px;padding:0;border-radius:50%;border:1.5px solid currentColor;background:none;color:inherit;
    display:inline-grid;place-items:center;cursor:pointer;opacity:.8;margin-inline-start:auto;font:inherit;font-weight:700;font-size:15px;line-height:1}
  .za-av:hover{opacity:1}
  .za-av svg{width:20px!important;height:20px!important;flex:none}
  .za-head .za-av svg{width:24px!important;height:24px!important}
  .za-av.on{opacity:1;border-color:transparent;background:var(--za-acc,#9a4a2c);color:#fff}
  .za-float{position:fixed;top:10px;left:10px;z-index:50}
  .za-dlg{margin:auto;inset:0;position:fixed;max-height:calc(100vh - 32px);overflow:auto;border:1px solid color-mix(in srgb,currentColor 22%,transparent);border-radius:14px;
    padding:20px 20px 22px;width:min(420px,calc(100vw - 32px));box-sizing:border-box;color:var(--za-fg);background:var(--za-bg);font:inherit}
  @media (max-width:600px){ .za-dlg{inset:auto 0 0 0;margin:0;width:100%;max-width:none;max-height:90vh;border-radius:18px 18px 0 0;border-bottom:0;padding-bottom:calc(22px + env(safe-area-inset-bottom))} }
  .za-dlg::backdrop{background:rgb(0 0 0 / .35)}
  .za-dlg h2{margin:0;font-size:1.2em}
  .za-dlg h3{margin:22px 0 8px;font-size:.78em;font-weight:600;letter-spacing:.06em;opacity:.6}
  .za-dlg p{margin:0 0 12px;font-size:.88em;opacity:.75}
  .za-dlg button,.za-dlg input{font:inherit;width:100%;box-sizing:border-box;padding:.65em .8em;border-radius:9px}
  .za-dlg input{border:1px solid color-mix(in srgb,currentColor 30%,transparent);background:transparent;color:inherit;margin-bottom:8px}
  .za-dlg input.za-code{letter-spacing:.35em;text-align:center;font-size:1.2em}
  .za-head{display:flex;align-items:center;gap:12px;padding-inline-end:28px}
  .za-head .za-av{width:46px;height:46px;font-size:19px;margin:0;cursor:default}
  .za-head div{min-width:0} .za-head small{display:block;opacity:.65;font-size:.82em;overflow:hidden;text-overflow:ellipsis}
  .za-main{border:0;background:var(--za-fg);color:var(--za-bg);cursor:pointer}
  .za-ghost{border:1px solid color-mix(in srgb,currentColor 30%,transparent);background:transparent;color:inherit;cursor:pointer;margin-bottom:8px}
  .za-ck{display:flex;gap:7px;align-items:flex-start;margin:6px 0 2px;font-size:.85em;line-height:1.4;opacity:.85;cursor:pointer;text-align:start}
  .za-ck input{width:auto!important;margin:2px 0 0!important;flex:none}
  .za-link{display:block;border:0!important;background:none;color:inherit;text-decoration:underline;cursor:pointer;opacity:.7;margin-top:4px;font-size:.85em!important}
  .za-or{text-align:center;margin:12px 0 8px;font-size:.82em;opacity:.6}
  .za-msg{min-height:1.2em;margin:2px 0 6px;font-size:.88em}
  .za-x{position:absolute;top:10px;inset-inline-end:10px;width:auto!important;border:0;background:none;color:inherit;font-size:1.2em;cursor:pointer;opacity:.6}
  .za-svc{display:flex;align-items:center;gap:12px;padding:10px 0;border-top:1px solid color-mix(in srgb,currentColor 12%,transparent);color:inherit;text-decoration:none}
  .za-svc:first-of-type{border-top:0}
  .za-svc i{flex:none;width:34px;height:40px;border-radius:17px 17px 3px 3px;border:2px solid #2a2a33;display:grid;place-items:center;color:#fff;font-style:normal;font-weight:700}
  .za-svc div{flex:1;min-width:0} .za-svc b{display:block;font-weight:600} .za-svc small{display:block;opacity:.7;font-size:.82em}
  .za-svc em{font-style:normal;opacity:.45}
  .za-row{display:flex;gap:8px} .za-row input{flex:1;margin:0} .za-row button{width:auto;flex:none}
  .za-danger{color:#a3262a;border-color:color-mix(in srgb,#a3262a 45%,transparent)}
  .za-legal{margin-top:14px!important;font-size:.8em!important;text-align:center} .za-legal a{color:inherit}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  /* the avatar: a standard person icon, the initial once signed in. data-host = where it goes:
     groups separated by ";" (one icon per group), each a comma list of fallbacks; "none" = no icon */
  const avatars = [];
  function makeAvatar(){
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'za-av';
    b.addEventListener('click', () => api.open());
    avatars.push(b); return b;
  }
  api.avatar = () => { const b = makeAvatar(); paintAvatars(); return b; };
  if(HOST !== 'none'){
    let placed = 0;
    HOST.split(';').forEach(group => {
      const host = group.split(',').map(s => document.querySelector(s.trim())).find(Boolean);
      if(host){ host.appendChild(makeAvatar()); placed++; }
    });
    if(!placed){ const b = makeAvatar(); b.classList.add('za-float'); document.body.appendChild(b); }
  }
  const displayName = u => (profile && profile.display_name) || (u && u.user_metadata && (u.user_metadata.display_name || u.user_metadata.full_name || u.user_metadata.name)) || '';
  const initial = u => (displayName(u) || (u && u.email) || '?').trim().charAt(0).toUpperCase();
  function paintAvatars(){
    const u = api.user;
    avatars.forEach(b => {
      b.classList.toggle('on', !!u);
      b.innerHTML = u ? esc(initial(u)) : PERSON;
      b.title = b.ariaLabel = u ? T.area : T.signIn;
    });
  }

  const dlg = document.createElement('dialog');
  dlg.className = 'za-dlg';
  document.body.appendChild(dlg);
  dlg.addEventListener('click', e => { if(e.target === dlg) dlg.close(); });

  const INSTALLED = !!window.ReactNativeWebView || (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
  let step = INSTALLED ? 'pw' : 'email', pendingEmail = '', notice = '';
  const startStep = () => INSTALLED ? 'pw' : 'email';
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const X = () => `<button type="button" class="za-x" aria-label="${T.close}">✕</button>`;

  /* ---------- what each service knows about you ---------- */
  function svcValue(s){
    if(s.site === SITE && LS){ try{ const v = LS.getItem(s.key); if(v != null) return v; }catch(e){} }
    return remote[s.site + '/' + s.key] || null;
  }
  function svcLines(s){
    if(!s.key) return { lines:[T.svcStore], href:s.url };
    const raw = svcValue(s); let d = null; try{ d = raw ? JSON.parse(raw) : null; }catch(e){}
    if(s.site === 'open-tnk'){
      if(!d) return { lines:[T.svcNone], href:s.url };
      const books = d.books || {}, ch = Object.values(books).reduce((a,b) => a + ((b && b.read) ? b.read.length : 0), 0);
      const marks = (d.marks || []).length, last = d.last;
      return { lines:[ last && BOOKS[last.slug] ? T.svcCont + ' ' + BOOKS[last.slug] + ' ' + hebNum(last.c) : T.svcNone,
                       T.svcTnk.replace('{c}', ch).replace('{m}', marks) ],
               href: s.url + (last ? '#' + last.slug + '/' + last.c : '') };
    }
    if(s.site === 'siddur'){
      if(!d) return { lines:[T.svcNone], href:s.url };
      const marks = (d.marks || []).length, last = d.last;
      return { lines:[ last && last.t ? T.svcCont + ' ' + last.t + (last.w ? ' · ' + last.w : '') : T.svcNone,
                       T.svcSid.replace('{m}', marks) ], href:s.url };
    }
    return { lines:[], href:s.url };
  }
  const services = () => `<h3>${T.myServices}</h3>` + SVCS.map(s => {
    const l = svcLines(s);
    return `<a class="za-svc" href="${esc(l.href)}"${s.site === SITE ? '' : ' target="_top"'}><i style="background:${s.color}">${s.letter}</i>
      <div><b>${esc(he ? s.name.he : s.name.en)}${s.site === SITE ? ` <em>· ${T.here}</em>` : ''}</b>${l.lines.map(x => `<small>${esc(x)}</small>`).join('')}</div></a>`;
  }).join('') + (api.user ? '' : `<p style="margin-top:6px">${T.svcSignIn}</p>`);

  /* ---------- the sign-in forms (signed out) ---------- */
  function authForms(){
    if(step === 'code') return `<div class="za-blk"><p>${T.sent}<br><span dir="ltr">${esc(pendingEmail)}</span></p>
        <p style="margin:0 0 6px">${T.haveCode}</p>
        <form data-code><input class="za-code" required inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{6,10}" maxlength="10" dir="ltr" placeholder="••••••" aria-label="${T.code}">
        <button type="submit" class="za-main">${T.enter}</button></form><div class="za-msg" role="status"></div>
        <button type="button" class="za-link" data-back>${T.other}</button></div>`;
    const g = GOOGLE ? `<button type="button" class="za-ghost" data-google>${T.google}</button><div class="za-or">${T.or}</div>` : '';
    if(step === 'pw' || step === 'signup'){
      const up = step === 'signup';
      return `<div class="za-blk">${g}<form data-pw="${up ? 'up' : 'in'}"><input type="email" name="email" required autocomplete="email" dir="ltr" placeholder="${T.email}" aria-label="${T.email}" value="${esc(pendingEmail)}">
        <input type="password" name="pw" required minlength="8" autocomplete="${up ? 'new-password' : 'current-password'}" dir="ltr" placeholder="${up ? T.newPassword : T.password}" aria-label="${T.password}">
        ${up ? `<label class="za-ck"><input type="checkbox" name="upd"> <span>${T.updates}</span></label>` : ''}
        <button type="submit" class="za-main">${up ? T.signup : T.enter}</button></form><div class="za-msg" role="status"></div>
        ${up ? `<button type="button" class="za-link" data-step="pw">${T.toSignin}</button>`
             : `<button type="button" class="za-link" data-forgot>${T.forgot}</button><button type="button" class="za-link" data-step="signup">${T.toSignup}</button>`}
        <button type="button" class="za-link" data-step="email">${T.useLink}</button></div>`;
    }
    return `<div class="za-blk">${g}<form data-email><input type="email" required autocomplete="email" dir="ltr" placeholder="${T.email}" aria-label="${T.email}" value="${esc(pendingEmail)}">
        <label class="za-ck"><input type="checkbox" name="upd"> <span>${T.updates}</span></label>
        <button type="submit" class="za-main">${T.send}</button></form><div class="za-msg" role="status"></div>
        <button type="button" class="za-link" data-step="pw">${T.usePw}</button></div>`;
  }

  /* the legal pages live on the Zion site (d-zion.org); one copy for all services */
  const LEGAL = 'https://d-zion.org';
  const legal = () => `<p class="za-legal"><a href="${LEGAL}/privacy" target="_blank" rel="noopener">${T.privacy}</a> · <a href="${LEGAL}/terms" target="_blank" rel="noopener">${T.terms}</a></p>`;

  function paint(){
    lang();
    const u = api.user;
    dlg.dir = he ? 'rtl' : 'ltr';
    paintAvatars();
    const head = `${X()}<div class="za-head"><span class="za-av${u ? ' on' : ''}" aria-hidden="true">${u ? esc(initial(u)) : PERSON}</span>
      <div><h2>${u ? esc(displayName(u) || T.area) : T.area}</h2><small${u ? ' dir="ltr"' : ''}>${u ? esc(u.email || '') : T.note}</small></div></div>`;
    if(!u){
      dlg.innerHTML = head + `<h3>${step === 'signup' ? T.signup : T.signIn}</h3>` + authForms() + services() + legal();
      return;
    }
    const here = api.settings ? `<button type="button" class="za-ghost" data-here>${esc(api.settings.label || T.hereSettings)}</button>` : '';
    dlg.innerHTML = head + services() + `
      <h3>${T.personal}</h3>
      <div class="za-blk"><form data-name class="za-row"><input name="n" maxlength="100" autocomplete="name" placeholder="${T.namePh}" aria-label="${T.namePh}" value="${esc(displayName(u))}"><button type="submit" class="za-ghost" style="margin:0">${T.save}</button></form>
        <div class="za-msg" role="status"></div>
        ${profile && 'updates_ok' in profile ? `<label class="za-ck"><input type="checkbox" data-upd${profile.updates_ok ? ' checked' : ''}> <span>${T.updatesShort}</span></label>` : ''}</div>
      ${here}
      ${KEYS.length ? `<p>${T.saved}</p>` : ''}
      <h3>${T.account}</h3>
      ${notice ? `<p><b>${notice}</b></p>` : ''}
      ${step === 'newpw' ? `<div class="za-blk"><p>${T.setPwNote}</p><form data-newpw><input type="password" required minlength="8" autocomplete="new-password" dir="ltr" placeholder="${T.newPassword}" aria-label="${T.newPassword}">
          <button type="submit" class="za-main">${T.save}</button></form><div class="za-msg" role="status"></div></div>`
          : `<button type="button" class="za-ghost" data-setpw>${T.setPw}</button>`}
      <button type="button" class="za-ghost" data-out>${T.signOut}</button>
      <button type="button" class="za-ghost" data-export>${T.export}</button>
      <button type="button" class="za-ghost za-danger" data-delete>${T.del}</button>
      ${legal()}`;
  }

  /* other services' state + the profile, fetched when the area opens */
  async function loadArea(){
    const c = api.client, u = api.user;
    if(!c || !u) return;
    try{
      const [d, p] = await Promise.all([
        c.from('user_data').select('site,key,value').in('key', SVCS.filter(s => s.key).map(s => s.key)),
        c.from('profiles').select('*').eq('id', u.id).maybeSingle()
      ]);
      if(!d.error){ remote = {}; d.data.forEach(r => remote[r.site + '/' + r.key] = r.value); }
      if(!p.error) profile = p.data || {};
      if(dlg.open && !dlg.querySelector('input:focus')) paint(); else paintAvatars();
    }catch(e){ console.error('zion-auth area', e); }
  }

  new MutationObserver(paint).observe(document.documentElement, { attributes:true, attributeFilter:['lang'] });
  paint();

  /* back to this page after the email link / Google, without the old hash */
  const back = () => location.origin + location.pathname + location.search;

  dlg.addEventListener('click', async e => {
    if(e.target.closest('.za-x')) return dlg.close();
    if(e.target.closest('[data-back]')){ step = 'email'; return paint(); }
    const go = e.target.closest('[data-step]');
    if(go){ const em = dlg.querySelector('input[type=email]'); if(em && em.value) pendingEmail = em.value.trim(); step = go.dataset.step; return paint(); }
    if(e.target.closest('[data-here]')){ dlg.close(); try{ api.settings.open(); }catch(err){} return; }
    if(e.target.closest('[data-setpw]')){ step = 'newpw'; paint(); const i = dlg.querySelector('[data-newpw] input'); if(i) i.focus(); return; }
    if(e.target.closest('[data-forgot]')){
      const msg = e.target.closest('.za-blk').querySelector('.za-msg'), em = (dlg.querySelector('input[type=email]').value || '').trim();
      if(!em){ msg.textContent = T.needEmail; return; }
      msg.textContent = T.sending;
      try{
        const c = await ready();
        const { error } = await c.auth.resetPasswordForEmail(em, { redirectTo: back() });
        if(error) throw error;
        msg.textContent = T.resetSent;
      }catch(err){ console.error(err); msg.textContent = T.failed; }
      return;
    }
    if(e.target.closest('[data-google]')){
      const c = await ready();
      await c.auth.signInWithOAuth({ provider:'google', options:{ redirectTo: back(), queryParams:{ prompt:'select_account' } } });
    } else if(e.target.closest('[data-export]')){
      const b = e.target.closest('[data-export]'); b.textContent = T.exporting;
      try{
        const c = await ready(), u = api.user;
        const [d, p, o] = await Promise.all([
          c.from('user_data').select('site,key,value,updated_at').eq('user_id', u.id),
          c.from('profiles').select('*').eq('id', u.id).maybeSingle(),
          c.from('store_orders').select('*').eq('user_id', u.id)
        ]);
        const out = { exported_at:new Date().toISOString(), account:{ id:u.id, email:u.email, created_at:u.created_at },
          profile:p.data || null, saved_data:(d.data || []).map(r => { let v = r.value; try{ v = JSON.parse(v); }catch(x){} return { ...r, value:v }; }),
          orders:o.data || [] };
        try{ const g = await c.from('contributions').select('*').eq('author_id', u.id); if(!g.error) out.contributions = g.data; }catch(x){}
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([JSON.stringify(out, null, 2)], { type:'application/json' }));
        a.download = 'zion-my-data.json'; document.body.appendChild(a); a.click(); a.remove();
      }catch(err){ console.error(err); alert(T.failed); }
      b.textContent = T.export;
    } else if(e.target.closest('[data-delete]')){
      if(!confirm(T.delAsk)) return;
      try{
        const c = await ready();
        const { error } = await c.rpc('delete_my_account');
        if(error) throw error;
        await c.auth.signOut({ scope:'local' });
        if(LS){ KEYS.forEach(k => { try{ rawRemove.call(LS, k); }catch(x){} }); [STAMPS, BASE].forEach(k => { try{ rawRemove.call(LS, k); }catch(x){} }); }
        alert(T.delDone); location.reload();
      }catch(err){ console.error(err); alert(T.failed); }
    } else if(e.target.closest('[data-out]')){
      const c = await ready();
      if(dirty.size) await push();
      const saved = !dirty.size;                    // everything reached the account
      await c.auth.signOut();
      const s = readStamps(); delete s.__user;
      if(saved && LS){                              // a shared device: don't leave your notes for the next person
        KEYS.forEach(k => { try{ rawRemove.call(LS, k); }catch(err){} delete s[k]; });
        try{ rawRemove.call(LS, BASE); }catch(err){}
      }
      writeStamps(s);
      if(saved && KEYS.length) return location.reload();
      step = startStep(); remote = {}; profile = null; notice = saved ? '' : T.notSaved; paint();
    }
  });

  /* the updates box in the personal area → profiles.updates_ok (own row; RLS) */
  dlg.addEventListener('change', async e => {
    const ck = e.target.closest('[data-upd]'); if(!ck || !api.user) return;
    try{
      const c = await ready();
      const { error } = await c.from('profiles').update({ updates_ok: ck.checked, updates_at: new Date().toISOString() }).eq('id', api.user.id);
      if(error) throw error;
      profile = Object.assign(profile || {}, { updates_ok: ck.checked });
    }catch(err){ console.error(err); ck.checked = !ck.checked; }
  });

  dlg.addEventListener('submit', async e => {
    e.preventDefault();
    const form = e.target, msg = form.closest('.za-blk').querySelector('.za-msg'), b = form.querySelector('button');
    b.disabled = true; msg.textContent = T.sending;
    try{
      const c = await ready();
      if(form.hasAttribute('data-name')){
        const n = form.n.value.trim().slice(0, 100) || null;
        const { error } = await c.from('profiles').update({ display_name:n }).eq('id', api.user.id);
        if(error) throw error;
        profile = Object.assign(profile || {}, { display_name:n }); paint();
        dlg.querySelector('[data-name]').closest('.za-blk').querySelector('.za-msg').textContent = T.nameSaved; return;
      }
      if(form.hasAttribute('data-pw')){
        const email = form.email.value.trim(), password = form.pw.value;
        pendingEmail = email;
        if(form.dataset.pw === 'up'){
          const { data, error } = await c.auth.signUp({ email, password, options:{ emailRedirectTo: back(), data: meta(form) } });
          if(error){ msg.textContent = /weak|short|least/i.test(error.message) ? T.weak : /registered|exists/i.test(error.message) ? T.exists : T.failed; b.disabled = false; return; }
          // an existing confirmed address comes back with no identities (Supabase hides that it exists)
          if(data.user && data.user.identities && data.user.identities.length === 0){ msg.textContent = T.exists; b.disabled = false; return; }
          if(data.session){ step = startStep(); paint(); loadArea(); return; }
          step = 'pw'; paint(); dlg.querySelector('[data-pw]').closest('.za-blk').querySelector('.za-msg').textContent = T.confirmSent; return;
        }
        const { error } = await c.auth.signInWithPassword({ email, password });
        if(error){ msg.textContent = /confirm/i.test(error.message) ? T.unconfirmed : T.badPw; b.disabled = false; return; }
        step = startStep(); paint(); loadArea(); return;
      }
      if(form.hasAttribute('data-newpw')){
        const { error } = await c.auth.updateUser({ password: form.querySelector('input').value });
        if(error){ msg.textContent = /weak|short|least/i.test(error.message) ? T.weak : T.failed; b.disabled = false; return; }
        step = startStep(); notice = T.pwSaved; paint();   // repaint after supabase's USER_UPDATED repaint
        return;
      }
      if(form.hasAttribute('data-email')){
        pendingEmail = form.querySelector('input').value.trim();
        const { error } = await c.auth.signInWithOtp({
          email: pendingEmail,
          options:{ emailRedirectTo: back(), data: meta(form) }
        });
        if(error) throw error;
        step = 'code'; paint();
        const ci = dlg.querySelector('.za-code'); if(ci) ci.focus();
      } else {
        const { error } = await c.auth.verifyOtp({ email: pendingEmail, token: form.querySelector('input').value.trim(), type:'email' });
        if(error){ msg.textContent = T.badCode; b.disabled = false; return; }
        step = startStep(); paint(); loadArea();
      }
    }catch(err){ console.error(err); msg.textContent = T.failed; b.disabled = false; }
  });

  /* the new account's metadata: site, the updates box, where they came from (only used when the account is created) */
  function meta(form){
    const ck = form.querySelector('input[name=upd]');
    const m = { site: SITE, updates: !!(ck && ck.checked) };
    if(REF) m.ref = REF;
    return m;
  }

  function theme(){
    const cs = getComputedStyle(document.body);
    let bg = cs.backgroundColor;
    if(!bg || bg === 'transparent' || bg === 'rgba(0, 0, 0, 0)') bg = getComputedStyle(document.documentElement).backgroundColor;
    if(!bg || bg === 'transparent' || bg === 'rgba(0, 0, 0, 0)') bg = '#fff';
    dlg.style.setProperty('--za-bg', bg); dlg.style.setProperty('--za-fg', cs.color);
  }

  /* ================= one sign-in for every *.d-zion.org site =================
     The session (a few KB of JSON) is kept in cookies on .d-zion.org, split into chunks under the 4 KB cookie limit
     (zion-auth.0, .1, …). Not HttpOnly — supabase-js reads it in the page, as it read localStorage before.
     Outside d-zion.org (preview URLs, the app's WebView) → null = supabase-js keeps using localStorage. */
  function cookieStore(){
    if(!/(^|\.)d-zion\.org$/.test(location.hostname) || window.ReactNativeWebView) return null;
    const CH = 3000, AGE = 400 * 86400, DOM = '; Domain=d-zion.org; Path=/; Secure; SameSite=Lax';
    const all = () => { const o = {}; document.cookie.split(';').forEach(p => { const i = p.indexOf('='); if(i > 0) o[p.slice(0, i).trim()] = p.slice(i + 1); }); return o; };
    const names = key => Object.keys(all()).filter(n => n.startsWith(key + '.') && /^\d+$/.test(n.slice(key.length + 1)));
    const store = {
      getItem(key){
        const o = all(), parts = [];
        for(let i = 0; (key + '.' + i) in o; i++) parts.push(o[key + '.' + i]);
        if(!parts.length) return null;
        try{ return decodeURIComponent(parts.join('')); }catch(e){ return null; }
      },
      setItem(key, value){
        const enc = encodeURIComponent(value), n = Math.ceil(enc.length / CH) || 1;
        for(let i = 0; i < n; i++) document.cookie = `${key}.${i}=${enc.slice(i * CH, (i + 1) * CH)}; Max-Age=${AGE}${DOM}`;
        names(key).forEach(c => { if(+c.slice(key.length + 1) >= n) document.cookie = `${c}=; Max-Age=0${DOM}`; });
      },
      removeItem(key){ names(key).forEach(c => { document.cookie = `${c}=; Max-Age=0${DOM}`; }); }
    };
    /* a session this site kept on its own before (localStorage) moves to the shared cookie once */
    try{
      for(const k of Object.keys(localStorage)) if(/^zion-auth/.test(k) && k !== STAMPS && k !== BASE){
        if(store.getItem(k) == null) store.setItem(k, localStorage.getItem(k));
        rawRemove.call(localStorage, k);
      }
    }catch(e){}
    return store;
  }

  /* ================= load the library after the page, restore the session ================= */
  let readyP = null;
  function ready(){
    if(readyP) return readyP;
    readyP = new Promise((res, rej) => {
      const init = () => {
        const c = window.supabase.createClient(zionDB.URL, zionDB.KEY, {
          auth:{ persistSession:true, autoRefreshToken:true, detectSessionInUrl:true, storageKey:'zion-auth',
                 storage: cookieStore() || undefined }
        });
        api.client = c;
        let lastId = null;
        c.auth.onAuthStateChange((ev, session) => {
          const u = session ? session.user : null;
          if(ev === 'PASSWORD_RECOVERY') step = 'newpw';
          emit(u);
          if(ev === 'PASSWORD_RECOVERY') setTimeout(() => api.open(), 0);
          if(u && u.id !== lastId){ setTimeout(pull, 0); setTimeout(loadArea, 0); }   // outside the callback, per supabase-js guidance
          lastId = u ? u.id : null;
        });
        res(c);
      };
      if(window.supabase && window.supabase.createClient) return init();
      if(!LIB) return rej(new Error('zion-auth: supabase library missing'));
      const s = document.createElement('script');
      s.src = LIB; s.async = true; s.onload = init; s.onerror = rej;
      document.head.appendChild(s);
    });
    return readyP;
  }
  const start = () => ready().catch(e => console.error('zion-auth', e));
  if(document.readyState === 'complete') start(); else window.addEventListener('load', start);
})();
