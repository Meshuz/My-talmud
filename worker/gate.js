/* ==========================================================================
   Zion gate — one password in front of the Zion sites while they are closed.

   The same file runs in all three Workers (zion-studio, my-tnk, my-siddur) — byte for byte; what differs per site lives
   in worker/site.js (its addresses, open pages, demo links, extra hosts, the health check). Change it in one repo,
   copy it to the other two in the same task (compare with md5sum: the three copies must match).
   (Clock — Meshuz/Clock — has its own older gate with the preview edition and the Claude connector; not this file.)
   - The password lives in the Worker secret GATE_PASSWORD (Cloudflare dashboard →
     the Worker → Settings → Variables and Secrets). The gate fails closed: no secret = the site
     shows "closed" to everyone. To open a site to the public, set the Worker variable GATE_OFF = "true".
   - Signing in once sets a cookie on .d-zion.org, so the same browser is let into
     all three sites (d-zion.org, mytnk., mysiddur.) for 30 days.
   - Changing the password signs everyone out (the cookie is derived from it).
   - A second, demo password (secret DEMO_PASSWORD — the same value in my-tnk and zion-studio; the siddur is not part
     of the demo, so my-siddur has no such secret and ignores the demo cookie) opens My TNK and Zion (the store and
     the gallery) for the people a demo is shared with (cookie zion_demo, also on .d-zion.org), except the full map of
     My TNK (/map, /classic, /read-v1), which sends them to the map's demo (/demo). It is accepted on the regular
     sign-in page and on the demo's own. Either password works anywhere; no DEMO_PASSWORD = no demo access
     (the demo then opens only with the main password).
   - A third, view-only password (secret GALLERY_PASSWORD — only in zion-studio; no secret = no such access) opens the
     gallery page of d-zion.org and nothing else: other addresses return to /gallery, and the cookie (zion_gallery) stays on
     d-zion.org only, so My TNK and the siddur still ask for a password. The Worker adds assets/gallery-view.js to the page,
     which takes the links off it. To end this access, delete or change the secret.
   - A guest password (secret GUEST_PASSWORD, in ONE Worker only — e.g. my-siddur) opens that whole site and nothing else:
     its cookie (zion_guest) is host-only, so the other sites never see it. The main password still opens everything.
   - Personal passwords (Nov 2026): one secret per person, named PASS_<NAME> (e.g. PASS_MATAN), in all three Workers
     with the same value. It opens what the main password opens — the three sites, as any visitor sees them (the
     admin-only layers stay closed: they need a Zion admin account, not a password) — with its own cookie
     (zion_pass_<name>, on .d-zion.org, derived from that password). To close one person's access, delete (or change)
     his secret in the three Workers; nobody else is signed out. The main password is not touched.
   - A shared, limited password (Dec 2026; secret SHARED_PASSWORD, only in the Workers it should open — my-talmud, my-siddur):
     opens only the addresses the site lists in worker/site.js → shared.pages, minus what is listed in shared.hide. Files of
     a hidden part are 404 / sent to shared.home here, in the Worker; the page also gets window.ZION_SHARED = {hide:[…]} so its
     buttons disappear. Its cookie (zion_shared, on .d-zion.org) opens nothing in a Worker without the secret. No secret or no
     SITE.shared = no such access. To end it, delete or change the secret; to hide more, add a key to shared.hide.
   - Passwords are compared in constant time. Rate-limit /__gate and /__demo with a Cloudflare rule (Security →
     WAF → Rate limiting rules) — a Worker alone cannot count attempts across requests.
   - Every response gets the security headers in SECURITY_HEADERS (below).
   - The addresses of the Zion sites (Nov 2026): /app is the site's app (the reading app), /map its map. The file
     behind /app and the site's older addresses of its app come from worker/site.js; an older address moves to /app
     (301, the rest of the address kept — the browser keeps the #…), so no link that was ever shared breaks.
   ========================================================================== */

import SITE from './site.js';   // this site's own addresses (worker/site.js — the one file here that differs per site)

const COOKIE = 'zion_gate';
const DAYS = 30;
/* files the browser fetches without cookies (install manifest, icons, robots) */
const PUBLIC = [/^\/robots\.txt$/, /^\/manifest\.webmanifest$/, /^\/favicon/, /^\/apple-touch-icon/,
                /^\/assets\/tnk-logo\//, /^\/assets\/mark\.svg$/, /^\/img\/icon/,
                /* the legal pages (d-zion.org) are readable before signing in — the sign-up form links to them */
                /^\/(privacy|terms|accessibility|credits)(\.html)?$/, /^\/assets\/(zion-bar|style)\.css$/, /^\/assets\/zion-logo\.jpg$/];

/* Share pages (My TNK): an interpretation shared by link (/share?t=<token>) opens for anyone who has the link,
   even while the site is closed — together with only the files that page needs. The page also gets its
   link-preview title/description (og:*) filled from the shared item, so WhatsApp/Facebook/Telegram show it.
   In the other Zion sites these paths do not exist, so this changes nothing there. */
const SHARE_PAGE = /^\/share(\.html)?$/;
const SHARE_PUBLIC = [SHARE_PAGE, /^\/books\.js$/, /^\/Json\/[a-z_]+\.json$/, /^\/assets\/(zion|site)\.css$/,
  /^\/assets\/zion-(db|auth|community)\.js$/, /^\/assets\/vendor\/supabase\.js$/, /^\/assets\/zion-logo\//, /^\/book\/fonts\/[\w-]+\.woff2$/];
/* Demo of the map (My TNK): /demo opens even while the site is closed — with the demo password (DEMO_PASSWORD, see
   above; no secret = /demo is open to anyone with the link). The main password (GATE_PASSWORD) also opens the demo. There is no second copy of the
   map — the Worker serves map.html itself and adds window.TNK_DEMO + assets/map-demo.js, which hides everything not
   in the demo (see that file). Only the files the demo needs go through without the password: the text, the per-book
   layers, the three demo layers' files (lexical, parallelisms; mitzvot are inside map.html) and the scripts/fonts the
   page loads. The full map (/map), the reader, the book and the other layers stay closed.
   In the other Zion sites /demo has no map.html behind it, so this changes nothing there. */
const DEMO_PAGE = /^\/demo\/?$/;
const DEMO_BLOCK = /^\/(map|classic|read-v1)(\.html)?\/?$/;   // the full map: demo visitors go to /demo instead
/* What the demo shows (27.11.2026, assets/map-demo.js): the layers mitzvot (inside map.html), lexical + links, parallelisms,
   text-parallels, leitwort, Talmud, Chazal (midrash), places (geo); the parasha / book / piece cards (cards), the
   compare tool (lexemes, imagery, entities) and the dvar Torah tool (patterns, questions, rare words); the quiz
   (text-parallels, entities). The site's code (assets/*.js, *.css) is not secret; RESTRICTED layers stay closed anyway. */
const DEMO_LAYERS = ['lexical', 'parallelisms', 'text-parallels', 'entities-index', 'leitwort', 'talmud', 'midrash', 'patterns'];
const DEMO_PUBLIC = [/^\/tanach-data\.js$/, /^\/books\.js$/, /^\/layers\/[a-z_-]+\.json$/,
  /^\/layers\/(entities|geo|cards|cards\/[a-z]+|lexemes|imagery|questions|rare-words)\/[a-z0-9_-]+\.json$/,
  /^\/assets\/[\w-]+\.(js|css)$/, /^\/assets\/vendor\/supabase\.js$/, /^\/assets\/tnk-logo\/[\w.-]+$/,
  /^\/book\/fonts\/[\w-]+\.woff2$/];
const SUPA = 'https://kthejmulogubopcsxywj.supabase.co', SUPA_KEY = 'sb_publishable_jpNudwK8XC0BQG28lxTSqw_VzbMRn99'; // public by design (RLS)
const BOOK_HE = {"genesis":"בראשית","exodus":"שמות","leviticus":"ויקרא","numbers":"במדבר","deuteronomy":"דברים","joshua":"יהושע","judges":"שופטים","i_samuel":"שמואל א","ii_samuel":"שמואל ב","i_kings":"מלכים א","ii_kings":"מלכים ב","isaiah":"ישעיהו","jeremiah":"ירמיהו","ezekiel":"יחזקאל","hosea":"הושע","joel":"יואל","amos":"עמוס","obadiah":"עובדיה","jonah":"יונה","micah":"מיכה","nahum":"נחום","habakkuk":"חבקוק","zephaniah":"צפניה","haggai":"חגי","zechariah":"זכריה","malachi":"מלאכי","psalms":"תהילים","proverbs":"משלי","job":"איוב","song_of_songs":"שיר השירים","ruth":"רות","lamentations":"איכה","ecclesiastes":"קהלת","esther":"אסתר","daniel":"דניאל","ezra":"עזרא","nehemiah":"נחמיה","i_chronicles":"דברי הימים א","ii_chronicles":"דברי הימים ב"};
const KIND_HE = { chidush:'חידוש', question:'שאלה', link:'קישור בין פסוקים', note:'הערה', route:'מסלול' };

/* Admin-only layers (My TNK): layers whose sources have not yet given permission (Nov 2026 legal review) are served
   only to a platform admin (public.platform_admins in Supabase). The page asks Supabase public.am_i_admin() with the
   signed-in user's token and, if true, POSTs the token to /__admin; the Worker checks it again with Supabase and sets an
   HttpOnly cookie (tnk_admin, signed with ADMIN_SECRET, or GATE_PASSWORD if unset). Without it these files are 404,
   whatever the gate, demo or GATE_OFF says. To release a layer: remove its pattern here (and its row from
   ADMIN_ROWS / ADMIN_OPTS in assets/zion-admin.js). */
const RESTRICTED = [/^\/layers\/(nechama|yemima|goodman)\//, /^\/layers\/(tracks|sugyot|remez-pr)\.json$/];
/* A site's own admin-only pages (worker/site.js → restricted, e.g. d-zion.org/plan): the same check, but without the
   cookie the browser is sent to the site's admin page (SITE.adminPage, default /admin) with ?next=, which signs it in
   (POST /__admin) and comes back. SITE.adminCookie names the cookie on that site, so two Workers with different secrets
   never overwrite each other's cookie on .d-zion.org.
   Read-only staff (Nov 2026; public.staff_viewers in Supabase, RPC staff_role() = 'viewer' — e.g. a strategy consultant):
   POST /__admin gives them a second cookie (<adminCookie>_view, signed 'zion-viewer-v1'), which opens only the pages in
   SITE.viewerPages (e.g. /plan). Never the admin-only layers (RESTRICTED) — those stay admin-only. */
const ADMIN_COOKIE = SITE.adminCookie || 'tnk_admin', ADMIN_DAYS = 30, VIEWER_COOKIE = ADMIN_COOKIE + '_view';

/* Search engines are kept out of every Zion site, gate on or off:
   /robots.txt disallows everything except link-preview bots, and every response carries X-Robots-Tag.
   To open a site to search later, set the Worker variable ALLOW_INDEXING = "true". */
const NOINDEX = 'noindex, nofollow';
/* Link-preview bots (LinkedIn, Facebook/WhatsApp/Instagram, X, Telegram, Slack, Discord) may read the pages so a shared
   link shows its title and image — they don't index anything. Search engines stay out (Disallow for everyone else). */
const PREVIEW_BOTS = ['LinkedInBot', 'facebookexternalhit', 'Facebot', 'Twitterbot', 'TelegramBot', 'Slackbot-LinkExpanding',
  'Slackbot', 'Discordbot', 'WhatsApp'];
const ROBOTS = PREVIEW_BOTS.map(b => `User-agent: ${b}\nAllow: /\n`).join('\n') + '\nUser-agent: *\nDisallow: /\n';

/* Security headers on every response. The CSP limits only what cannot break the pages (framing, <base>, plugins,
   form targets); a script/connect allow-list comes later, once inline scripts are counted. */
const SECURITY_HEADERS = {
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(self), geolocation=(), payment=(), usb=()',   // microphone: the feedback button's recording (zion-report.js)
  'Content-Security-Policy': "frame-ancestors 'self'; base-uri 'self'; object-src 'none'; form-action 'self'"
};

export default {
  async fetch(request, env) {
    const res = await handle(request, env);
    let out = new Response(res.body, res);
    /* what every HTML page of the site gets added at the end of <body> (worker/site.js → inject; e.g. the feedback button) */
    if (SITE.inject && out.status === 200 && typeof HTMLRewriter !== 'undefined' && /^text\/html/.test(out.headers.get('Content-Type') || '')) {
      out = new HTMLRewriter().on('body', { element(el) { el.append(SITE.inject, { html: true }); } }).transform(out);
    }
    for (const [k, v] of Object.entries(SECURITY_HEADERS)) out.headers.set(k, v);
    if (env.ALLOW_INDEXING !== 'true') out.headers.set('X-Robots-Tag', NOINDEX);
    return out;
  }
};

async function handle(request, env) {
    if (env.ALLOW_INDEXING !== 'true' && new URL(request.url).pathname === '/robots.txt') {
      return new Response(ROBOTS, { headers: {
        'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'public, max-age=3600' } });
    }
    const url = new URL(request.url);
    /* another hostname of this Worker that only points somewhere on the site (worker/site.js → hosts) */
    if (SITE.hosts && SITE.hosts[url.hostname]) return Response.redirect(SITE.hosts[url.hostname], 302);
    /* the site's app: older addresses move to /app; /app itself is served by the app's page (SITE.app) */
    if (SITE.app && ((SITE.moved || []).includes(url.pathname) || url.pathname === '/app/')) {
      return Response.redirect(url.origin + '/app' + url.search, 301);
    }
    if (SITE.app && url.pathname === '/app') env = appEnv(env);
    if (url.pathname === '/__admin' && request.method === 'POST') return adminSignIn(request, env, url);
    if (url.pathname === '/__admin/out') return adminOut(url);
    /* visitor numbers for the admin portal (worker/site.js → stats). Its own check — a Zion admin's sign-in — so it
       answers the same with the gate on or off, and never to anyone else. */
    if (url.pathname === '/__stats' && SITE.stats) return stats(request, env, url);
    const ownRestricted = (SITE.restricted || []).some(re => re.test(url.pathname));
    if (ownRestricted || RESTRICTED.some(re => re.test(url.pathname))) {
      const viewerPage = ownRestricted && (SITE.viewerPages || []).some(re => re.test(url.pathname));
      if (!(await adminOk(request, env)) && !(viewerPage && await adminOk(request, env, VIEWER_COOKIE, 'zion-viewer-v1:'))) {
        if (ownRestricted) return new Response(null, { status: 302, headers: { 'Cache-Control': 'no-store',
          Location: url.origin + (SITE.adminPage || '/admin') + '?next=' + encodeURIComponent(url.pathname + url.search) } });
        return new Response('Not found', { status: 404, headers: { 'Cache-Control': 'no-store' } });
      }
      const r = await env.ASSETS.fetch(request), o = new Response(r.body, r);
      o.headers.set('Cache-Control', 'private, no-store');
      return o;
    }
    if (SHARE_PAGE.test(url.pathname)) return sharePage(request, env);
    if (SHARE_PUBLIC.some(re => re.test(url.pathname))) return env.ASSETS.fetch(request);
    /* a demo link (worker/site.js: demoLink): the demo map at this address, for anyone who has the link, gate or not;
       it also gives this browser the demo (only the demo, only on this host) for DAYS — see demoLinkOk */
    if (SITE.demoLink && SITE.demoLink.test(url.pathname)) return demoLinkPage(request, env, url);
    /* pages this site opens to anyone with the link, gate or not (worker/site.js: open + openPage) */
    if ((SITE.open || []).some(re => re.test(url.pathname))) return SITE.openPage ? SITE.openPage(request, env, url) : env.ASSETS.fetch(request);
    /* the demo's files (assets/*.js|css, layers…): opened here only for a demo visitor. Anyone else falls through to the
       normal gate below — otherwise every visitor without a demo or main-password cookie (GATE_OFF, a personal, guest or
       gallery password) got 401 for the site's own css and js (28.11.2026: d-zion.org without styles). */
    if ((env.DEMO_PASSWORD || readCookie(request, DEMO_LINK_COOKIE)) && !DEMO_PAGE.test(url.pathname) &&
        url.pathname !== '/__demo' && demoFile(url.pathname)) {
      if (await demoOk(request, env) || await demoLinkOk(request, env)) return env.ASSETS.fetch(request);
    } else if ((env.DEMO_PASSWORD || readCookie(request, DEMO_LINK_COOKIE)) && (DEMO_PAGE.test(url.pathname) || url.pathname === '/__demo')) {
      const stop = await demoGate(request, env, url);
      if (stop) return stop;
      return DEMO_PAGE.test(url.pathname) ? demoPage(request, env) : env.ASSETS.fetch(request);
    }

    if (env.GATE_OFF === 'true') return serve(request, env, url);      // site open to the public
    const pass = env.GATE_PASSWORD;
    if (!pass) return closed();                              // fails closed: a missing secret never opens the site

    const token = await sign(pass);

    if (url.pathname === '/__gate' && request.method === 'POST') {
      const form = await request.formData();
      const next = safeNext(form.get('next'));
      if (await same(form.get('password'), pass)) {
        return new Response(null, { status: 303, headers: {
          'Location': next,
          'Set-Cookie': cookie(url.hostname, token, DAYS * 86400),
          'Cache-Control': 'no-store'
        }});
      }
      if (env.DEMO_PASSWORD && await same(form.get('password'), env.DEMO_PASSWORD)) return demoSignIn(url, env, next);
      if (env.GALLERY_PASSWORD && await same(form.get('password'), env.GALLERY_PASSWORD)) return gallerySignIn(env);
      if (env.GUEST_PASSWORD && await same(form.get('password'), env.GUEST_PASSWORD)) return guestSignIn(env, next);
      for (const [name, p] of personal(env)) if (await same(form.get('password'), p)) return personSignIn(url, name, p, next);
      if (env.SHARED_PASSWORD && SITE.shared && await same(form.get('password'), env.SHARED_PASSWORD)) return sharedSignIn(url, env, next);
      return page(next, true);
    }
    if (url.pathname === '/__gate/out') {
      const h = new Headers({ 'Location': '/', 'Cache-Control': 'no-store' });
      h.append('Set-Cookie', cookie(url.hostname, '', 0));
      h.append('Set-Cookie', cookie(url.hostname, '', 0, DEMO_COOKIE));
      h.append('Set-Cookie', cookie('', '', 0, GALLERY_COOKIE));
      h.append('Set-Cookie', cookie('', '', 0, GUEST_COOKIE));
      h.append('Set-Cookie', cookie(url.hostname, '', 0, SHARED_COOKIE));
      for (const name of personCookies(request)) h.append('Set-Cookie', cookie(url.hostname, '', 0, name));
      return new Response(null, { status: 303, headers: h });
    }

    if (await same(readCookie(request, COOKIE), token)) return serve(request, env, url);
    if (await guestOk(request, env)) return serve(request, env, url);
    if (await personOk(request, env)) return serve(request, env, url);
    if (await sharedOk(request, env)) return sharedServe(request, env, url);
    /* this site's own open addresses (worker/site.js → public), for every visitor, demo and gallery ones included */
    if ((SITE.public || []).some(re => re.test(url.pathname))) return env.ASSETS.fetch(request);
    if (await demoOk(request, env)) {
      if (DEMO_BLOCK.test(url.pathname)) return Response.redirect(url.origin + '/demo' + url.search, 302);
      return env.ASSETS.fetch(request);
    }
    if (await galleryOk(request, env)) return galleryOnly(request, env, url);
    if (PUBLIC.some(re => re.test(url.pathname))) return env.ASSETS.fetch(request);
    return page(url.pathname + url.search, false);
}

/* the demo's own password: null = let the request through, otherwise the response to send */
const DEMO_COOKIE = 'zion_demo';
const DEMO_TEXT = { action: '/__demo', title: 'מפת התנ״ך שלי · הדגמה', h1: 'מפת התנ״ך שלי · הדגמה',
  p: 'הכניסה להדגמה בסיסמה שקיבלתם.', en: 'My TNK map — demo. Please enter the password you received.',
  ph: 'סיסמה · Password', btn: 'כניסה · Enter', hash: true };
async function demoGate(request, env, url) {
  const dpass = env.DEMO_PASSWORD;
  if (url.pathname === '/__demo' && request.method === 'POST' && dpass) {
    const form = await request.formData();
    const next = demoNext(form.get('next'));
    if (await same(form.get('password'), dpass)) return demoSignIn(url, env, next);
    if (env.GATE_PASSWORD && await same(form.get('password'), env.GATE_PASSWORD)) {
      return new Response(null, { status: 303, headers: { 'Location': next, 'Cache-Control': 'no-store',
        'Set-Cookie': cookie(url.hostname, await sign(env.GATE_PASSWORD), DAYS * 86400) }});
    }
    return page(next, true, DEMO_TEXT);
  }
  if (url.pathname === '/__demo') return Response.redirect(url.origin + '/demo', 303);
  if (await demoOk(request, env)) return null;
  if (await demoLinkOk(request, env)) return null;
  if (env.GATE_PASSWORD && await same(readCookie(request, COOKIE), await sign(env.GATE_PASSWORD))) return null;
  if (DEMO_PAGE.test(url.pathname)) return page('/demo' + url.search, false, DEMO_TEXT);
  return new Response('Unauthorized', { status: 401, headers: { 'Cache-Control': 'no-store' } });
}
/* the demo cookie — on .d-zion.org, so the same sign-in opens the store and the gallery too (not the siddur) */
async function demoOk(request, env) {
  return !!env.DEMO_PASSWORD && await same(readCookie(request, DEMO_COOKIE), await sign(env.DEMO_PASSWORD, 'zion-demo-v1'));
}
async function demoSignIn(url, env, next) {
  return new Response(null, { status: 303, headers: { 'Location': next, 'Cache-Control': 'no-store',
    'Set-Cookie': cookie(url.hostname, await sign(env.DEMO_PASSWORD, 'zion-demo-v1'), DAYS * 86400, DEMO_COOKIE) }});
}
function demoNext(n) {
  n = String(n || '');
  return /^\/demo([?#]|$)/.test(n) && !/[\\\x00-\x1f]/.test(n) ? n : '/demo';
}

/* the view-only password: the gallery page, without its links, and the files it needs — nothing else */
const GALLERY_COOKIE = 'zion_gallery';
async function galleryOk(request, env) {
  return !!env.GALLERY_PASSWORD && await same(readCookie(request, GALLERY_COOKIE), await sign(env.GALLERY_PASSWORD, 'zion-gallery-v1'));
}
async function gallerySignIn(env) {
  /* no host passed to cookie(): the cookie stays on this site, not on .d-zion.org */
  return new Response(null, { status: 303, headers: { 'Location': '/gallery', 'Cache-Control': 'no-store',
    'Set-Cookie': cookie('', await sign(env.GALLERY_PASSWORD, 'zion-gallery-v1'), DAYS * 86400, GALLERY_COOKIE) }});
}
async function galleryOnly(request, env, url) {
  if (url.pathname.startsWith('/assets/') || PUBLIC.some(re => re.test(url.pathname))) return env.ASSETS.fetch(request);
  if (url.pathname !== '/gallery') return Response.redirect(url.origin + '/gallery' + url.search, 302);
  /* a fresh GET: a conditional request could answer 304 and leave the browser with a full copy of the page */
  const res = await env.ASSETS.fetch(new Request(url, { method: 'GET' }));
  if (!res.ok) return res;
  const html = (await res.text())
    .replace(/<script[^>]*\ssrc="assets\/zion-auth\.js"[^>]*><\/script>\s*/, '')   // no sign-in on this view
    .replace('</head>', '<script src="assets/gallery-view.js"></script>\n</head>');
  const headers = new Headers(res.headers);
  headers.set('Content-Type', 'text/html; charset=utf-8');
  headers.set('Cache-Control', 'private, no-store');
  headers.delete('ETag');
  return new Response(html, { status: 200, headers });
}

/* the guest password (secret GUEST_PASSWORD, set only in the Worker of the one site it should open): the whole of THIS
   site, nothing else. Its cookie (zion_guest) stays on this host, never on .d-zion.org, and is derived from the guest
   password, so no other Zion site accepts it; the master password still opens every site. Changing or deleting the secret ends it. */
const GUEST_COOKIE = 'zion_guest';
async function guestOk(request, env) {
  return !!env.GUEST_PASSWORD && await same(readCookie(request, GUEST_COOKIE), await sign(env.GUEST_PASSWORD, 'zion-guest-v1'));
}
async function guestSignIn(env, next) {
  return new Response(null, { status: 303, headers: { 'Location': next, 'Cache-Control': 'no-store',
    'Set-Cookie': cookie('', await sign(env.GUEST_PASSWORD, 'zion-guest-v1'), DAYS * 86400, GUEST_COOKIE) }});
}

/* personal passwords (secrets PASS_<NAME>): the main password's reach, one person's own cookie — see the top */
const PERSON_PREFIX = 'zion_pass_';
function personal(env) {
  return Object.keys(env).filter(k => /^PASS_[A-Z0-9_]{1,40}$/.test(k) && typeof env[k] === 'string' && env[k])
    .map(k => [k.slice(5).toLowerCase(), env[k]]);
}
async function personOk(request, env) {
  for (const [name, p] of personal(env)) {
    const c = readCookie(request, PERSON_PREFIX + name);
    if (c && await same(c, await sign(p, 'zion-pass-v1:' + name))) return true;
  }
  return false;
}
async function personSignIn(url, name, p, next) {
  return new Response(null, { status: 303, headers: { 'Location': next, 'Cache-Control': 'no-store',
    'Set-Cookie': cookie(url.hostname, await sign(p, 'zion-pass-v1:' + name), DAYS * 86400, PERSON_PREFIX + name) }});
}
function personCookies(request) {
  return (request.headers.get('Cookie') || '').split(';').map(x => x.trim().split('=')[0])
    .filter(k => /^zion_pass_[a-z0-9_]{1,40}$/.test(k));
}

/* the shared, limited password (secret SHARED_PASSWORD + SITE.shared — see the top):
   shared = { home, pages: [regex…], parts: { key: [regex of its files…] }, hide: [key…] } */
const SHARED_COOKIE = 'zion_shared';
async function sharedOk(request, env) {
  return !!(env.SHARED_PASSWORD && SITE.shared) &&
    await same(readCookie(request, SHARED_COOKIE), await sign(env.SHARED_PASSWORD, 'zion-shared-v1'));
}
async function sharedSignIn(url, env, next) {
  return new Response(null, { status: 303, headers: { 'Cache-Control': 'no-store',
    'Location': sharedAllowed(new URL(next, url).pathname) ? next : SITE.shared.home,
    'Set-Cookie': cookie(url.hostname, await sign(env.SHARED_PASSWORD, 'zion-shared-v1'), DAYS * 86400, SHARED_COOKIE) }});
}
/* checked on the decoded address, so an encoded letter (/data/%73ugya/) or a doubled slash is no way around a hidden part */
function sharedAllowed(path) {
  const S = SITE.shared;
  try { path = decodeURIComponent(path); } catch (e) { return false; }
  if (/[%\\\x00-\x1f]|\/\/|\/\.\.?(\/|$)/.test(path)) return false;
  return S.pages.some(re => re.test(path)) && !(S.hide || []).some(k => ((S.parts || {})[k] || []).some(re => re.test(path)));
}
async function sharedServe(request, env, url) {
  const S = SITE.shared;
  if (!sharedAllowed(url.pathname)) {
    if (PUBLIC.some(re => re.test(url.pathname))) return env.ASSETS.fetch(request);
    if (request.method === 'GET' && /text\/html/.test(request.headers.get('Accept') || '') && url.pathname !== S.home) {
      return new Response(null, { status: 302, headers: { 'Location': S.home, 'Cache-Control': 'no-store' } });
    }
    return new Response('Not found', { status: 404, headers: { 'Cache-Control': 'no-store' } });
  }
  if (!S.html.test(url.pathname)) return env.ASSETS.fetch(request);
  /* a page: a fresh GET (a 304 would leave the browser with a copy that hides nothing), with the list of hidden parts */
  const res = await env.ASSETS.fetch(new Request(url, { method: 'GET' }));
  if (!res.ok) return res;
  const tag = '<script>window.ZION_SHARED=' + JSON.stringify({ hide: S.hide || [] }) + '</script>';
  const html = (await res.text()).replace(/<meta charset="?utf-8"?\s*\/?>/i, m => m + tag);
  const headers = new Headers(res.headers);
  headers.set('Cache-Control', 'private, no-store');
  headers.delete('ETag');
  return new Response(html, { status: 200, headers });
}

/* /app: whatever the gate decides, the file that answers is the app's page (SITE.app) */
function appEnv(env) {
  const assets = env.ASSETS;
  const fetch = (r) => { const u = new URL(r.url); u.pathname = SITE.app; return assets.fetch(new Request(u, r)); };
  return Object.create(env, { ASSETS: { value: { fetch } } });
}

/* behind the gate: /demo is served by demoPage even when there is no demo password (main password only);
   /__health answers on a site that has a health check (worker/site.js → health) */
function serve(request, env, url) {
  if (url.pathname === '/__health' && SITE.health) return health(request, env, url);
  return DEMO_PAGE.test(url.pathname) ? demoPage(request, env) : env.ASSETS.fetch(request);
}

/* a missing GATE_PASSWORD with the gate on: say the site is closed instead of opening it */
function closed() {
  return new Response('<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>ציון</title><body style="font-family:system-ui;text-align:center;padding:60px 16px">האתר סגור כרגע. · This site is closed for now.</body></html>',
    { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Retry-After': '3600' } });
}

/* /__health — is every Zion site, database and build alive? (worker/site.js → health: sites, supabase, repos)
   A site answers "gate" (the password page — fine while the sites are closed), "open" (GATE_OFF), "closed" (GATE_PASSWORD
   missing — a fault) or an error. CI needs the secret GITHUB_TOKEN (read-only, Actions + contents); without it, no CI rows. */
async function health(request, env, url) {
  const H = SITE.health, t0 = Date.now();
  const timed = async (fn) => { const s = Date.now();
    try { return Object.assign(await Promise.race([fn(), new Promise((_, no) => setTimeout(() => no(new Error('timeout')), 8000))]), { ms: Date.now() - s }); }
    catch (e) { return { ok: false, state: 'error', error: String(e.message || e), ms: Date.now() - s }; } };
  const sites = Promise.all((H.sites || []).map(s => timed(async () => {
    if (new URL(s.url).hostname === url.hostname) return { ok: true, state: 'self' };   // this Worker answered this request
    const r = await fetch(s.url, { redirect: 'manual', headers: { 'User-Agent': 'zion-health' } });
    const body = r.status === 401 || r.status === 503 ? await r.text() : '';
    const state = r.status === 401 && body.includes('name="password"') ? 'gate' : r.status === 503 && /closed/.test(body) ? 'closed'
      : r.status < 400 ? 'open' : 'error';
    return { ok: state === 'gate' || state === 'open', state, status: r.status };
  }).then(x => Object.assign({ name: s.name, url: s.url }, x))));
  const dbs = Promise.all((H.supabase || []).map(d => timed(async () => {
    const r = await fetch(d.url + '/auth/v1/health', { headers: { apikey: d.key } });
    return { ok: r.ok, state: r.ok ? 'up' : 'error', status: r.status };
  }).then(x => Object.assign({ name: d.name }, x))));
  const gh = (path) => fetch('https://api.github.com/' + path, { headers: { 'Authorization': 'Bearer ' + env.GITHUB_TOKEN,
    'Accept': 'application/vnd.github+json', 'User-Agent': 'zion-health' } }).then(r => r.ok ? r.json() : Promise.reject(new Error('GitHub ' + r.status)));
  const ci = !env.GITHUB_TOKEN ? Promise.resolve(null) : Promise.all((H.repos || []).map(repo => timed(async () => {
    const [c, runs] = await Promise.all([gh(`repos/${repo}/commits/main`), gh(`repos/${repo}/commits/main/check-runs?per_page=30`)]);
    const checks = (runs.check_runs || []).map(x => ({ name: x.name, state: x.conclusion || x.status }));
    const bad = checks.some(x => ['failure', 'timed_out', 'cancelled', 'action_required'].includes(x.state));
    const pending = checks.some(x => !x.state || ['queued', 'in_progress'].includes(x.state));
    return { ok: !bad, state: bad ? 'red' : pending ? 'running' : 'green', checks,
      commit: { sha: c.sha.slice(0, 7), msg: String(c.commit.message).split('\n')[0].slice(0, 90), at: c.commit.committer.date } };
  }).then(x => Object.assign({ repo }, x))));
  const [s, d, c] = await Promise.all([sites, dbs, ci]);
  const all = [...s, ...d, ...(c || [])];
  return new Response(JSON.stringify({ at: new Date().toISOString(), ms: Date.now() - t0, ok: all.every(x => x.ok), sites: s, supabase: d, ci: c }),
    { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
}

/* /__stats — Cloudflare Web Analytics for the Zion sites, for a signed-in Zion admin only.
   Needs, on this Worker: the secret CF_API_TOKEN (a token with Account → Account Analytics → Read) and the variable
   CF_ACCOUNT_ID. Without them it answers { configured: false } and the portal says what to add.
   The admin check: the browser sends its Supabase session token; we ask Supabase am_i_admin() with it. */
async function stats(request, env, url) {
  const json = (o, status = 200) => new Response(JSON.stringify(o), { status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store' } });
  const S = SITE.stats, auth = request.headers.get('Authorization') || '';
  if (!/^Bearer [\w.-]{20,}$/.test(auth)) return json({ error: 'sign in' }, 401);
  try {
    const r = await fetch(S.supabase.url + '/rest/v1/rpc/am_i_admin', { method: 'POST',
      headers: { apikey: S.supabase.key, Authorization: auth, 'Content-Type': 'application/json' }, body: '{}' });
    if (!r.ok || (await r.json()) !== true) return json({ error: 'not an admin' }, 403);
  } catch (e) { return json({ error: 'auth check failed' }, 502); }
  if (!env.CF_API_TOKEN || !env.CF_ACCOUNT_ID) return json({ configured: false });

  const days = Math.min(Math.max(parseInt(url.searchParams.get('days'), 10) || 30, 1), 90);
  const to = new Date(), from = new Date(to.getTime() - (days - 1) * 864e5), d = x => x.toISOString().slice(0, 10);
  const cacheKey = new Request(`https://stats.cache/${url.hostname}/${days}/${d(to)}`);
  const cache = typeof caches !== 'undefined' ? caches.default : null;
  const hit = cache && await cache.match(cacheKey);
  if (hit) return json(await hit.json());

  const F = '(limit: $n, filter: { date_geq: $from, date_leq: $to }';
  const query = `query ($acct: String!, $from: Date!, $to: Date!, $n: Int!) { viewer { accounts(filter: { accountTag: $acct }) {
    byDay: rumPageloadEventsAdaptiveGroups${F}, orderBy: [date_ASC]) { count sum { visits } dimensions { date requestHost } }
    pages: rumPageloadEventsAdaptiveGroups${F}, orderBy: [count_DESC]) { count dimensions { requestHost requestPath } }
    refs: rumPageloadEventsAdaptiveGroups${F}, orderBy: [sum_visits_DESC]) { sum { visits } dimensions { refererHost } }
    countries: rumPageloadEventsAdaptiveGroups${F}, orderBy: [sum_visits_DESC]) { sum { visits } dimensions { countryName } }
    devices: rumPageloadEventsAdaptiveGroups${F}, orderBy: [sum_visits_DESC]) { sum { visits } dimensions { deviceType } } } } }`;
  let body;
  try {
    const r = await fetch('https://api.cloudflare.com/client/v4/graphql', { method: 'POST',
      headers: { Authorization: 'Bearer ' + env.CF_API_TOKEN, 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, variables: { acct: env.CF_ACCOUNT_ID, from: d(from), to: d(to), n: 2000 } }) });
    body = await r.json();
  } catch (e) { return json({ configured: true, error: 'Cloudflare: ' + String(e.message || e) }, 502); }
  if (body.errors && body.errors.length) return json({ configured: true, error: 'Cloudflare: ' + body.errors.map(e => e.message).join('; ') }, 502);
  const A = (((body.data || {}).viewer || {}).accounts || [])[0] || {};
  const hosts = new Set(S.hosts || []), mine = x => !hosts.size || hosts.has(x.dimensions.requestHost);
  const top = (rows, key, n) => (rows || []).filter(x => (x.dimensions[key] || '') !== '').slice(0, n)
    .map(x => ({ name: x.dimensions[key], visits: (x.sum || {}).visits || 0 }));
  const out = { configured: true, at: new Date().toISOString(), from: d(from), to: d(to), days,
    byDay: (A.byDay || []).filter(mine).map(x => ({ date: x.dimensions.date, host: x.dimensions.requestHost, visits: x.sum.visits, views: x.count })),
    pages: (A.pages || []).filter(mine).slice(0, 15).map(x => ({ host: x.dimensions.requestHost, path: x.dimensions.requestPath, views: x.count })),
    refs: top(A.refs, 'refererHost', 10), countries: top(A.countries, 'countryName', 10), devices: top(A.devices, 'deviceType', 5) };
  if (cache) await cache.put(cacheKey, new Response(JSON.stringify(out), { headers: { 'Cache-Control': 'max-age=900' } }));
  return json(out);
}

/* constant-time comparison of two secrets (hash both so the lengths are equal) */
async function same(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || !a || !b) return false;
  const enc = new TextEncoder();
  const [x, y] = await Promise.all([crypto.subtle.digest('SHA-256', enc.encode(a)), crypto.subtle.digest('SHA-256', enc.encode(b))]);
  if (crypto.subtle.timingSafeEqual) return crypto.subtle.timingSafeEqual(x, y);
  const u = new Uint8Array(x), v = new Uint8Array(y); let d = 0;
  for (let i = 0; i < u.length; i++) d |= u[i] ^ v[i];
  return d === 0;
}

/* a file the demo page needs (layers: only the per-book files and DEMO_LAYERS) */
function demoFile(path) {
  if (!DEMO_PUBLIC.some(re => re.test(path))) return false;
  const m = path.match(/^\/layers\/([a-z_-]+)\.json$/);
  return !m || m[1] in BOOK_HE || DEMO_LAYERS.includes(m[1]);
}

/* /demo = map.html in demo mode (assets/map-demo.js), with its own title and link-preview tags */
async function demoPage(request, env) {
  const url = new URL(request.url);
  if (url.pathname !== '/demo') return Response.redirect(url.origin + '/demo' + url.search + url.hash, 301);
  return demoRender(url, env, 'מפת התנ״ך שלי · הדגמה',
    'כל התנ״ך כמשטח אחד — לזום החוצה אל 39 הספרים ופנימה עד הפסוק, עם זיקות, תקבולות ותרי״ג מצוות. The whole Tanakh as one map.');
}
/* a demo link (SITE.demoLink, e.g. My TNK's /parasha?p=<id> — the weekly quiz on the map): the demo at its own address,
   its preview text from SITE.demoLinkMeta, and a cookie that lets this browser load the demo's files. The cookie is
   host-only (not .d-zion.org): it opens the demo of this site and nothing else — not the full map, not the store. */
const DEMO_LINK_COOKIE = 'zion_demolink';
function demoLinkKey(env) { return env.DEMO_PASSWORD || env.GATE_PASSWORD || ''; }
async function demoLinkOk(request, env) {
  const k = demoLinkKey(env), c = readCookie(request, DEMO_LINK_COOKIE);
  return !!k && !!c && await same(c, await sign(k, 'zion-demolink-v1'));
}
async function demoLinkPage(request, env, url) {
  const meta = (SITE.demoLinkMeta && await SITE.demoLinkMeta(url, env)) || {};
  const res = await demoRender(url, env, meta.title || 'מפת התנ״ך שלי', meta.desc || '');
  const k = demoLinkKey(env);
  if (res.ok && k) res.headers.append('Set-Cookie', cookie('', await sign(k, 'zion-demolink-v1'), DAYS * 86400, DEMO_LINK_COOKIE));
  return res;
}
async function demoRender(url, env, title, desc) {
  const res = await env.ASSETS.fetch(new Request(new URL('/map', url.origin), { method: 'GET' }));
  if (!res.ok) return res;
  const out = new HTMLRewriter()
    .on('head', { element(e) {
      /* before the map's own scripts: demo flag, and only verse addresses (#slug/c/v) and #quiz as deep links */
      e.prepend('<script>window.TNK_DEMO=true;if(location.hash&&!/^#([a-z_]+\\/\\d+(\\/\\d+)?|quiz(\\/[a-z_-]+(\\/[1-3])?)?)$/.test(location.hash))history.replaceState(null,"",location.pathname+location.search);</script>', { html: true });
      e.append(`<meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${esc(url.origin + url.pathname + url.search)}"><meta name="description" content="${esc(desc)}">`, { html: true });
    }})
    .on('title', { element(e) { e.setInnerContent(title); } })
    .on('body', { element(e) { e.append('<script src="assets/map-demo.js"></script>', { html: true }); } })
    .transform(res);
  const headers = new Headers(out.headers);
  headers.set('Cache-Control', 'no-cache');
  return new Response(out.body, { status: 200, headers });
}

/* the share page with its link-preview tags filled from the shared item (no item → the page as is) */
async function sharePage(request, env) {
  const res = await env.ASSETS.fetch(request);
  const url = new URL(request.url);
  const t = (url.searchParams.get('t') || '').toLowerCase();
  if (!res.ok || !/^[a-z0-9]{16}$/.test(t)) return res;
  let d = null;
  try {
    const r = await fetch(SUPA + '/rest/v1/rpc/shared_get', { method: 'POST',
      headers: { 'apikey': SUPA_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_token: t }) });
    if (r.ok) d = await r.json();
  } catch (e) { d = null; }
  if (!d || typeof d !== 'object') return res;
  const heb = n => { const o = '״אבגדהוזחט', te = ' יכלמנסעפצ'; let s = ''; if (n >= 100) { s += 'קרשת'[Math.floor(n / 100) - 1]; n %= 100; }
    if (n === 15) return s + 'טו'; if (n === 16) return s + 'טז'; return (s + (n >= 10 ? te[Math.floor(n / 10)] : '') + (n % 10 ? o[n % 10] : '')).trim(); };
  const a = (d.anchors || [])[0], p = d.payload || {};
  const ref = a && BOOK_HE[a.b] ? `${BOOK_HE[a.b]} ${heb(a.c)} ${heb(a.v)}` : '';
  const named = d.title || (d.kind === 'route' ? p.name : d.kind === 'link' ? p.label : '');
  const title = named || `${KIND_HE[d.kind] || 'פרשנות'}${ref ? ' על ' + ref : ''}`;
  const by = d.author ? ` · ${d.author}` : '';
  const body = String(d.body || p.note || '').replace(/\s+/g, ' ').trim();
  const desc = (body ? (body.length > 180 ? body.slice(0, 178) + '…' : body) + ' — ' : '') + `${ref ? ref + by + ' · ' : ''}התנ״ך שלי`;
  const set = v => ({ element(e) { e.setAttribute('content', v); } });
  return new HTMLRewriter()
    .on('title', { element(e) { e.setInnerContent(`${title} · התנ״ך שלי`); } })
    .on('meta[property="og:title"]', set(title))
    .on('meta[property="og:description"]', set(desc))
    .on('head', { element(e) { e.append(`<meta property="og:url" content="${esc(url.origin + '/share?t=' + t)}">`, { html: true }); } })
    .transform(res);
}

/* ---- admin-only layers ---- */
function adminSecret(env) { return env.ADMIN_SECRET || env.GATE_PASSWORD || ''; }
async function adminOk(request, env, name = ADMIN_COOKIE, tag = 'zion-admin-v1:') {
  const secret = adminSecret(env), c = readCookie(request, name);
  if (!secret || !c) return false;
  const [exp, mac] = c.split('.');
  if (!/^\d+$/.test(exp || '') || +exp < Date.now()) return false;
  return same(mac, await sign(secret, tag + exp));
}
async function adminSignIn(request, env, url) {
  const json = (o, extra, h = new Headers()) => { h.set('Content-Type', 'application/json'); h.set('Cache-Control', 'no-store');
    for (const [k, v] of Object.entries(extra || {})) h.set(k, v); return new Response(JSON.stringify(o), { headers: h }); };
  const secret = adminSecret(env);
  const m = /^Bearer\s+(\S+)$/.exec(request.headers.get('Authorization') || '');
  if (!secret || !m) return json({ admin: false });
  const rpc = async (fn) => {
    try {
      const r = await (env.SUPA_FETCH || fetch)(SUPA + '/rest/v1/rpc/' + fn, { method: 'POST', body: '{}',
        headers: { apikey: SUPA_KEY, Authorization: 'Bearer ' + m[1], 'Content-Type': 'application/json' } });
      return r.ok ? await r.json() : null;
    } catch (e) { return null; }
  };
  const admin = (await rpc('am_i_admin')) === true;
  const viewer = !admin && (SITE.viewerPages || []).length > 0 && (await rpc('staff_role')) === 'viewer';
  const exp = String(Date.now() + ADMIN_DAYS * 86400e3), h = new Headers();
  h.append('Set-Cookie', admin ? cookie(url.hostname, exp + '.' + await sign(secret, 'zion-admin-v1:' + exp), ADMIN_DAYS * 86400, ADMIN_COOKIE)
                               : cookie(url.hostname, '', 0, ADMIN_COOKIE));
  h.append('Set-Cookie', viewer ? cookie(url.hostname, exp + '.' + await sign(secret, 'zion-viewer-v1:' + exp), ADMIN_DAYS * 86400, VIEWER_COOKIE)
                                : cookie(url.hostname, '', 0, VIEWER_COOKIE));
  return json({ admin, viewer }, null, h);
}
function adminOut(url) {
  const h = new Headers({ 'Cache-Control': 'no-store' });
  h.append('Set-Cookie', cookie(url.hostname, '', 0, ADMIN_COOKIE));
  h.append('Set-Cookie', cookie(url.hostname, '', 0, VIEWER_COOKIE));
  return new Response(null, { status: 204, headers: h });
}

async function sign(pass, msg = 'zion-gate-v1') {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey('raw', enc.encode(pass), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const mac = await crypto.subtle.sign('HMAC', key, enc.encode(msg));
  return [...new Uint8Array(mac)].map(b => b.toString(16).padStart(2, '0')).join('');
}

function cookie(host, value, maxAge, name = COOKIE) {
  /* one sign-in for every *.d-zion.org site; elsewhere (preview URLs) only this host */
  const domain = /(^|\.)d-zion\.org$/.test(host) ? '; Domain=d-zion.org' : '';
  return `${name}=${value}; Path=/; Max-Age=${maxAge}; HttpOnly; Secure; SameSite=Lax${domain}`;
}

function readCookie(request, name) {
  const all = request.headers.get('Cookie') || '';
  for (const part of all.split(';')) {
    const [k, ...v] = part.trim().split('=');
    if (k === name) return v.join('=');
  }
  return null;
}

/* only a path on this site: no //host, no /\host (browsers read it as //host), no control characters */
function safeNext(n) {
  n = String(n || '/');
  return /^\/(?![\/\\])/.test(n) && !/[\\\x00-\x1f]/.test(n) ? n : '/';
}

function esc(s) {
  return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

function page(next, wrong, t = {}) {
  t = Object.assign({ action: '/__gate', title: 'ציון · כניסה', h1: 'האתרים של ציון בבנייה', p: 'הכניסה בינתיים בסיסמה.',
    en: 'Zion sites are being built. Entry by password for now.', ph: 'סיסמה', btn: 'כניסה', hash: false }, t);
  const html = `<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>${esc(t.title)}</title>
<style>
  :root{--paper:#FAFAF8;--ink:#1E2125;--gloss:#6A6F76;--rule:#E3E1DD;--cu:#B06A3B;--cu-deep:#874A24}
  *{box-sizing:border-box}
  body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px 16px;background:var(--paper);color:var(--ink);
    font-family:'Assistant',system-ui,-apple-system,'Segoe UI',Arial,sans-serif}
  main{width:min(360px,100%);text-align:center}
  .mark{font:500 64px/1 Georgia,'Times New Roman',serif;color:var(--cu);letter-spacing:.02em}
  h1{font:300 26px/1.3 Georgia,'Times New Roman',serif;margin:18px 0 6px}
  p{color:var(--gloss);margin:0 0 26px;font-size:15px;line-height:1.6}
  form{display:flex;flex-direction:column;gap:12px}
  input{font:inherit;font-size:17px;padding:12px 14px;border:1px solid #C9D0DC;border-radius:2px;background:#fff;text-align:center}
  input:focus{outline:none;border-color:var(--cu)}
  button{font:inherit;font-size:16px;font-weight:600;min-height:46px;border:0;border-radius:2px;color:#fff;cursor:pointer;
    background:linear-gradient(120deg,#7A4020 0%,#9A5A31 45%,#B5743F 55%,#7A4020 100%)}
  .err{color:#A3262A;font-size:15px;margin:0}
  .en{margin-top:28px;font-size:13px;color:var(--gloss)}
</style></head>
<body><main>
  <div class="mark" aria-hidden="true">צ</div>
  <h1>${esc(t.h1)}</h1>
  <p>${esc(t.p)}</p>
  <form method="post" action="${esc(t.action)}">
    <input type="hidden" name="next" value="${esc(next)}">
    <input type="password" name="password" placeholder="${esc(t.ph)}" aria-label="${esc(t.ph)}" autocomplete="current-password" autofocus required>
    ${wrong ? '<p class="err" role="alert">הסיסמה לא נכונה.</p>' : ''}
    <button type="submit">${esc(t.btn)}</button>
  </form>
  ${t.hash ? '<script>/* the verse address (#slug/c/v) never reaches the server — keep it for after sign-in */var f=document.forms[0];if(location.hash&&f.next.value.indexOf("#")<0)f.next.value+=location.hash;</script>' : ''}
  <div class="en" lang="en" dir="ltr">${esc(t.en)}</div>
  <div class="en">© 2026 משולם זוסמן · כל הזכויות שמורות<br><span lang="en" dir="ltr">© 2026 Meshulam Zussman · All rights reserved</span></div>
</main></body></html>`;
  return new Response(html, { status: 401, headers: {
    'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' } });
}
