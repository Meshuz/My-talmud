/* This site's own addresses, for worker/gate.js (the gate is the same file in every Zion repo; this file is not).
   The convention on every Zion site: /app = the site's app, /map = its map.
   Here: /map = map.html (the map of the Mishnah, served without .html), /app = the same map (the sugyot now live inside it, around the Mishnah); the old /sugyot addresses move to /app.
   open: the logo for link previews, and the demo page /hello (an explanation of the map with a short video and
   screenshots — Meshulam, 18.12.2026), open to anyone with the link even while the site is closed. The map itself stays behind the gate. */
export default {
  app: '/map',
  moved: ['/sugyot.html', '/sugyot/'],
  open: [/^\/assets\/(favicon|talmud-mark)\.svg$/, /^\/hello(\.html)?\/?$/, /^\/assets\/talmud\.css$/, /^\/assets\/demo\/[\w.-]+\.(jpg|mp4)$/]
};
