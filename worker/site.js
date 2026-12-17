/* This site's own addresses, for worker/gate.js (the gate is the same file in every Zion repo; this file is not).
   The convention on every Zion site: /app = the site's app, /map = its map.
   Here: /map = map.html (the map of the Mishnah, served without .html), /app = sugyot.html (the moons of the Talmud).
   open: the logo for link previews, open to anyone even while the site is closed. */
export default {
  app: '/sugyot',
  moved: ['/sugyot.html', '/sugyot/'],
  open: [/^\/assets\/(favicon|talmud-mark)\.svg$/]
};
