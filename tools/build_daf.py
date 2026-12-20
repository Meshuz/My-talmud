"""צורת הדף: רש״י ותוספות לכל עמוד בבבלי — data/bavli/rt/<מסכת>.json = {"2a": [[[ד״ה, פירוש], …] רש״י, [[…]] תוספות], …}.
מקור: ייצוא ספריא (storage.googleapis.com/sefaria-export), ״Vilna Edition״ — נוסח דפוס וילנא. בלקוח הם מסודרים סביב הגמרא
בעזרת daf-renderer (MIT, assets/vendor/daf-renderer.js). שימוש: python3 tools/build_daf.py [מסכת …]"""
import json, os, sys, re, urllib.request, urllib.parse
D = os.path.join(os.path.dirname(__file__), '..', 'data', 'bavli')
SEDER = {'Berakhot': 'Zeraim', 'Niddah': 'Tahorot'}
for t in 'Shabbat Eruvin Pesachim Yoma Sukkah Beitzah Rosh_Hashanah Taanit Megillah Moed_Katan Chagigah'.split(): SEDER[t.replace('_', ' ')] = 'Moed'
for t in 'Yevamot Ketubot Nedarim Nazir Sotah Gittin Kiddushin'.split(): SEDER[t] = 'Nashim'
for t in 'Bava_Kamma Bava_Metzia Bava_Batra Sanhedrin Makkot Shevuot Avodah_Zarah Horayot'.split(): SEDER[t.replace('_', ' ')] = 'Nezikin'
for t in 'Zevachim Menachot Chullin Bekhorot Arakhin Temurah Keritot Meilah Tamid'.split(): SEDER[t] = 'Kodashim'
BASE = 'https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Rishonim on Talmud/'

def get(com, en):
    u = BASE + f'{com}/Seder {SEDER[en]}/{com} on {en}/Hebrew/merged.json'
    try:
        with urllib.request.urlopen(urllib.parse.quote(u, safe=':/')) as r: return json.load(r)
    except Exception as e:
        print('  אין', com, en, e); return None

def clean(s):
    s = re.sub(r'<[^>]+>', '', s).replace('\u00a0', ' ')
    return re.sub(r'\s+', ' ', s).strip()

def amud(i): return '%d%s' % (i // 2 + 1, 'ab'[i % 2])

def split(c):
    c = clean(c); m = re.match(r'(.{1,120}?)\s*[–-]\s+(.*)$', c)
    return [m.group(1), m.group(2)] if m else ['', c]

def per_amud(d):
    out = {}
    if not d: return out
    for i, segs in enumerate(d['text']):
        cs = [split(c) for seg in (segs or []) for c in (seg if isinstance(seg, list) else [seg]) if c and clean(c)]
        if cs: out[amud(i)] = cs
    return out

L = json.load(open(os.path.join(D, 'layout.json')))
want = sys.argv[1:] or [t['en'] for t in L['trs']]
os.makedirs(os.path.join(D, 'rt'), exist_ok=True)
for en in want:
    r, t = per_amud(get('Rashi', en)), per_amud(get('Tosafot', en))
    out = {a: [r.get(a, []), t.get(a, [])] for a in sorted(set(r) | set(t), key=lambda a: (int(a[:-1]), a[-1]))}
    p = os.path.join(D, 'rt', en.replace(' ', '_') + '.json')
    json.dump(out, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(en, len(out), 'עמודים', os.path.getsize(p) // 1024, 'KB')
