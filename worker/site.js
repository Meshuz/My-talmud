/* This site's own addresses, for worker/gate.js (the gate is the same file in every Zion repo; this file is not).
   The convention on every Zion site: /app = the site's app, /map = its map.
   Here: /map = map.html (the map of the Mishnah, served without .html), /app = the same map (the sugyot now live inside it, around the Mishnah); the old /sugyot addresses move to /app.
   open: the logo for link previews, and the demo page /hello (an explanation of the map with a short video and
   screenshots — Meshulam, 18.12.2026), open to anyone with the link even while the site is closed. The map itself stays behind the gate. */
export default {
  app: '/map',
  moved: ['/sugyot.html', '/sugyot/'],
  /* הסיסמה המשותפת (סוד SHARED_PASSWORD; משולם, 22.12.2026: ״גישה לאתר התלמוד, טיפה מוגבלת, עם אופציה להסתיר דברים״).
     להסתיר חלק = להוסיף את המפתח שלו ל-hide; להחזיר = למחוק אותו משם. מי שנכנס בסיסמה הראשית רואה תמיד הכול.
     מפות: yer ירושלמי · shm ספר המצוות · rambam משנה תורה · tur טור · sa שולחן ערוך · tos תוספתא · mhl מדרשי הלכה ·
           rbh מדרש רבה · agd מדרשי אגדה · zhr זוהר
     לימוד: learn הלכה ממקורה · sugya פתיחת סוגיה · kamdat המשנה בשיטת כאמד״ט · yomi לימוד יומי · shelf ארון הספרים
     קווים: shas מסורת הש״ס · torah תורה אור · ein עין משפט
     שכבות (רק הכפתור מוסתר, הנתון יושב בתוך קובצי הטקסט): bsrc · hsrc · bha · bmh · daf */
  shared: {
    home: '/map',
    html: /^\/(map|app|shelf)$/,
    pages: [/^\/(map|app|shelf|sw\.js)$/, /^\/assets\//, /^\/data\//, /^\/img\//],
    parts: Object.assign(
      Object.fromEntries(['yer', 'shm', 'rambam', 'tur', 'sa', 'tos', 'mhl', 'rbh', 'agd', 'zhr', 'learn', 'sugya', 'kamdat']
        .map(k => [k, [new RegExp('^/data/' + k + '/')]])),
      Object.fromEntries(['shas', 'torah', 'ein'].map(k => [k, [new RegExp('^/data/links/' + k + '\\.json$')]])),
      { yomi: [/^\/data\/yomi\.json$/], shelf: [/^\/shelf$/, /^\/data\/shelf\.json$/] }),
    hide: ['shelf']
  },
  open: [/^\/assets\/favicon\.svg$/, /^\/assets\/logo\/[\w-]+\.(svg|png)$/, /^\/(hello|study)(\.html)?\/?$/, /^\/assets\/talmud\.css$/, /^\/assets\/demo\/[\w.-]+\.(jpg|mp4)$/]
};
