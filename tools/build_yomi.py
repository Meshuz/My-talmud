#!/usr/bin/env python3
"""לימוד יומי (משולם, 19.12.2026): הלוחות ומיקום כל דף בשורות המפה → data/yomi.json

  python3 tools/build_yomi.py /tmp/yomi_tables.json

הלוחות (סדר המסכתות בדף היומי, מספר הפרקים בכל הלכות ברמב״ם, דפי שקלים בירושלמי) — מ-@hebcal/learning
(tools/yomi_tables.mjs). המשנה היומית — שתי משניות ביום לפי סדר המשניות במפה (אותו מספור כמו ב-hebcal, 4,192).
מיקום הדפים: תחילת כל דף (עמוד א׳) בשורות המסכת במפה, מתוך סימני העמודים (am) שבקבצי הטקסט —
[מספר שורה, חלק השורה שבו מתחיל הדף]; דף שאין לו סימן — באמצע בין שכניו (מקורב).
שקלים (בירושלמי, בלי דפים במהדורה): לפי טבלת הדפים של hebcal (פרק:הלכה:קטע), באופן יחסי בתוך ההלכה — מקורב.
"""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = json.load(open(sys.argv[1]))

def norm(s): return re.sub(r'[^a-z]', '', s.lower())
ALIAS = {'berachot': 'Berakhot', 'gitin': 'Gittin', 'babakamma': 'Bava Kamma', 'babametzia': 'Bava Metzia',
         'bababatra': 'Bava Batra', 'bechorot': 'Bekhorot', 'arachin': 'Arakhin', 'roshhashana': 'Rosh Hashanah'}

bav = json.load(open(os.path.join(ROOT, 'data/bavli/layout.json')))
yer = json.load(open(os.path.join(ROOT, 'data/yer/layout.json')))
rmb = json.load(open(os.path.join(ROOT, 'data/rambam/layout.json')))
bav_by = {norm(t['en']): t for t in bav['trs']}

def dafs_of(en, first, last):
    """תחילת כל דף first..last+1 (האחרון = סוף המסכת) בשורות המסכת"""
    d = json.load(open(os.path.join(ROOT, 'data/bavli/t/%s.json' % en.replace(' ', '_'))))
    lines = d['lines']; nl = len(lines); st = {}
    for li, wi, a in d['am']:
        m = re.match(r'(\d+)a$', a)
        if not m: continue
        n = int(m.group(1))
        if n in st: continue
        nw = max(1, len(lines[li].split(' ')))
        st[n] = round(li + wi / nw, 3)
    pos = []
    for n in range(first, last + 2):
        pos.append(st.get(n) if n <= last else nl)
    if pos[0] is None: pos[0] = 0
    # השלמת חסרים — באמצע בין השכנים
    i = 0
    while i < len(pos):
        if pos[i] is None:
            j = i
            while pos[j] is None: j += 1
            a, b = pos[i - 1], pos[j]
            for k in range(i, j): pos[k] = round(a + (b - a) * (k - i + 1) / (j - i + 1), 3)
            i = j
        i += 1
    miss = [first + i for i in range(len(pos) - 1) if (first + i) not in st]
    return pos, miss

daf_trs = []; daf_pos = {}
for name, last in TB['bavli'].items():
    first = {'Kinnim': 23, 'Tamid': 26, 'Midot': 34}.get(name, 2)
    lastd = {'Kinnim': 25, 'Tamid': 33, 'Midot': 37}.get(name, last)
    key = norm(name); key = norm(ALIAS.get(key, name))
    if name == 'Shekalim':
        daf_trs.append(['yer', 'Shekalim', 'שקלים', first, lastd]); continue
    if name in ('Kinnim', 'Midot'):
        daf_trs.append(['mishna', {'Kinnim': 'Kinnim', 'Midot': 'Middot'}[name], {'Kinnim': 'קינים', 'Midot': 'מדות'}[name], first, lastd]); continue
    t = bav_by[key]
    pos, miss = dafs_of(t['en'], first, lastd)
    if name == 'Tamid':   # תמיד מתחיל בכ״ה ע״ב — השורות שלפני כ״ו נלמדות עם קינים כ״ה
        pass
    if miss: print('  חסרים סימני דף ב-%s: %s' % (t['en'], miss), file=sys.stderr)
    daf_trs.append(['bavli', t['en'], t['he'], first, lastd]); daf_pos[t['en']] = pos

# שקלים בירושלמי: מיקום כל דף לפי פרק:הלכה:קטע
ysh = next(t for t in yer['trs'] if t['en'] == 'Shekalim')
li = 0; hal = {}
for ci, c in enumerate(ysh['chs']):
    for hi, tl in enumerate(c['tiles']):
        n = sum(g[2] for s in tl['sugs'] for g in s['segs']); hal[(ci + 1, hi + 1)] = (li, n); li += n
ynl = li
mx = {}
refs = {}
for d, r in TB['shek'].items():
    a, b = (r.split('-') + [r])[:2]; A = [int(x) for x in a.split(':')]
    refs[d] = A
    B = [int(x) for x in b.split(':')]
    full_b = A[:3 - len(B)] + B
    for (c, h, s) in (A, full_b):
        mx[(c, h)] = max(mx.get((c, h), 1), s)
spos = []
for n in range(2, 23):
    c, h, s = refs['%da' % n]
    l0, nn = hal.get((c, h), (ynl, 0))
    spos.append(round(l0 + nn * (s - 1) / max(1, mx[(c, h)]), 2))
spos.append(ynl)
daf_pos['Shekalim'] = spos

# רמב״ם: ספרי הלוח ⇄ ההלכות שבמפה
rm_by = {norm(t['en']): t for t in rmb['trs']}
INTRO = {'Transmission of the Oral Law': ('הקדמת הרמב״ם', ['', '', '']),
         'Positive Mitzvot': ('מניין המצוות — עשה', ['א–פג', 'פד–קסו', 'קסז–רמח']),
         'Negative Mitzvot': ('מניין המצוות — לא תעשה', ['א–קכב', 'קכג–רמה', 'רמו–שסה']),
         'Overview of Mishneh Torah Contents': ('תוכן החיבור', ['', '', ''])}
books = []
for name, n in TB['mt'].items():
    if name in INTRO:
        he, parts = INTRO[name]; books.append([None, he, n, 0, parts]); continue
    t = rm_by[norm(name)]
    books.append([t['en'], t['he'], n, sum(len(c['tiles']) for c in t['chs'])])
r3 = [list(b) for b in books]
for b in r3:
    if b[0] == 'The_Order_of_Prayer': b[2] = 5
    if b[0] == 'Leavened_and_Unleavened_Bread': b[2] = 8
assert sum(b[2] for b in books) == 1017 and sum(b[2] for b in r3) == 1017

out = {
    'src': 'לוחות: @hebcal/learning (BSD-2-Clause). מיקום הדפים במפה — לפי סימני העמודים של המהדורה, מקורב.',
    'daf': {'start': '1975-06-24', 'len': 2711, 'trs': daf_trs, 'pos': daf_pos},
    'mishna': {'start': '1947-05-20', 'per': 2, 'len': 2096},
    'r1': {'start': '1984-04-29', 'len': 1017, 'per': 1, 'books': books},
    'r3': {'start': '1984-04-29', 'len': 339, 'per': 3, 'books': r3},
    'check': TB['chk'],
}
assert sum(t[4] - t[3] + 1 for t in daf_trs) == 2711
json.dump(out, open(os.path.join(ROOT, 'data/yomi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('data/yomi.json', os.path.getsize(os.path.join(ROOT, 'data/yomi.json')))
