"""כרטיס לימוד ״הלכה ממקורה״ — בונה את data/learn/<id>.json.
כל ציטוט נבדק מול הנוסח שבמפות (אחרי הסרת ניקוד, טעמים וסימני פיסוק), וממופה לשורה במפה.
שימוש: python3 tools/build_learn.py [נתיב ל-Json של Open-tnk]"""
import json, re, sys, os
TNK = sys.argv[1] if len(sys.argv) > 1 else '../open-tnk/Json'
D = os.path.join(os.path.dirname(__file__), '..', 'data')

def norm(s):
    s = re.sub(r'[\u0591-\u05C7]', '', s)          # ניקוד וטעמים
    s = s.replace('־', ' ').replace('״', '"').replace('׳', "'")
    s = re.sub(r'[^\u05D0-\u05EA"\' ]', ' ', s)
    s = re.sub(r'(?<=[\u05D0-\u05EA])["\']', '', s)   # ק"ש → קש
    s = re.sub(r'["\']', '', s)
    return re.sub(r'\s+', ' ', s).strip()

def find_line(lines, quote):
    """מחזיר את מספר השורה שבה מתחיל הציטוט, או זורק שגיאה"""
    acc, starts = [], []
    pos = 0
    for l in lines:
        n = norm(l); starts.append(pos); acc.append(n); pos += len(n) + 1
    big = ' '.join(acc); q = norm(quote)
    i = big.find(q)
    if i < 0: raise SystemExit('לא נמצא: ' + quote)
    if big.find(q, i + 1) >= 0: print('  (מופיע יותר מפעם אחת, נלקח הראשון):', quote)
    li = max(j for j, s in enumerate(starts) if s <= i)
    n = max(1, len([s for s in starts if i <= s < i + len(q)]) + 1)
    return li, n

def tm(key, file, quote):
    lines = json.load(open(os.path.join(D, key, 't', file)))['lines']
    li, n = find_line(lines, quote)
    return {'map': key, 'tr': file[:-5], 'li': li, 'n': n}

def strip_taamim(s):
    return re.sub(r'[\u0591-\u05AF\u05BD\u05C0]', '', s).replace('׀', '')

mish = json.load(open(os.path.join(D, 'mishna.json')))
def mishna(ti, ci, mi, quote):
    t = mish['tractates'][ti]; txt = t['ch'][ci][mi]
    if norm(quote) not in norm(txt): raise SystemExit('לא נמצא במשנה: ' + quote)
    return {'mishna': [ti, ci, mi]}

def verse(slug, ref, quote):
    v = json.load(open(os.path.join(TNK, slug + '.json')))['verses'][ref]
    if norm(quote) not in norm(v): raise SystemExit('לא נמצא בפסוק: ' + quote)
    return strip_taamim(v)

# --- הלכות קריאת שמע: זמן הקריאה ---
S = []
def step(**k): S.append(k)

v67 = verse('deuteronomy', '6:7', 'ובשכבך ובקומך')
step(era='תורה', ref='דברים ו, ז', quote=v67, at={'tanakh': ['deuteronomy', 6]},
     why='המקור: ״ובשכבך ובקומך״ — קריאה בשעה ששוכבים ובשעה שקמים. מכאן שתי קריאות בכל יום, ומכאן גם זמנן.')
step(era='תורה', ref='דברים יא, יט · במדבר טו, לז–מא', quote=None, at={'tanakh': ['deuteronomy', 11]},
     why='שלוש הפרשות שקוראים: ״שמע״ (דברים ו, ד–ט), ״והיה אם שמע״ (דברים יא, יג–כא, וגם בה ״ובשכבך ובקומך״), ופרשת ציצית (במדבר טו, לז–מא).')
v1119 = verse('deuteronomy', '11:19', 'ובשכבך ובקומך')
S[-1]['quote'] = v1119
q = 'מאימתי קורין את שמע בערבית משעה שהכהנים נכנסים לאכל בתרומתן'
step(era='משנה', ref='משנה ברכות א, א', quote=None, at=mishna(0, 0, 0, q),
     why='המשנה פותחת בזמן הקריאה בערב: מצאת הכוכבים (שעה שהכהנים הטמאים טובלים ואוכלים בתרומתם), עד סוף האשמורה הראשונה; ולחכמים עד חצות.')
S[-1]['quote'] = mish['tractates'][0]['ch'][0][0].split('.')[0] + '. ' + mish['tractates'][0]['ch'][0][0].split('.')[1].strip() + '…'
q = 'מאימתי קורין את שמע בשחרית משיכיר בין תכלת ללבן'
step(era='משנה', ref='משנה ברכות א, ב', quote=None, at=mishna(0, 0, 1, q),
     why='ובבוקר: משיכיר בין תכלת ללבן, עד הנץ החמה; ולרבי יהושע — עד שלוש שעות, ״שכן דרך בני מלכים לעמוד בשלוש שעות״.')
S[-1]['quote'] = mish['tractates'][0]['ch'][0][1].split('.')[0] + '. ' + mish['tractates'][0]['ch'][0][1].split('.')[1].strip() + '…'
q = 'דכתיב בשכבך ובקומך והכי קתני זמן קריאת שמע'
step(era='תלמוד', ref='בבלי ברכות ב ע״א', quote='תנא היכא קאי דקתני מאימתי… אקרא קאי, דכתיב ״בשכבך ובקומך״, והכי קתני: זמן קריאת שמע דשכיבה אימת?',
     at=tm('bavli', 'Berakhot.json', q),
     why='הגמרא שואלת על מה סומכת המשנה כששואלת ״מאימתי״ — ועונה: על הפסוק ״בשכבך ובקומך״. המשנה היא פירוש הפסוק.')
q = 'ואחרים אומרים משיראה את חברו רחוק ד אמות ויכירנו אמר רב הונא הלכה כאחרים'
step(era='תלמוד', ref='בבלי ברכות ט ע״ב', quote='ואחרים אומרים: משיראה את חברו רחוק ד׳ אמות ויכירנו. אמר רב הונא: הלכה כאחרים. אמר אביי: לתפילין — כאחרים, לק״ש — כותיקין.',
     at=tm('bavli', 'Berakhot.json', q),
     why='הגמרא מכריעה: תחילת הזמן — כש״אחרים״, משיראה את חברו ויכירנו; ומצוה מן המובחר — כוותיקין, שגומרים אותה עם הנץ החמה.')
q = 'פעמים בכל יום קוראין קש בערב ובבקר שנאמר ובשכבך ובקומך'
step(era='ראשונים', ref='רמב״ם, הלכות קריאת שמע א, א', quote='פעמים בכל יום קוראין ק״ש — בערב ובבקר, שנאמר ״ובשכבך ובקומך״…',
     at=tm('rambam', 'Rambam.json', q),
     why='הרמב״ם פותח את ההלכות בפסוק עצמו: שתי קריאות ביום, בזמן ששוכבים ובזמן שקמים.')
q = 'ואי זה הוא זמנה ביום מצותה שיתחיל לקרות קודם הנץ החמה'
step(era='ראשונים', ref='רמב״ם, הלכות קריאת שמע א, יא', quote='ואי זה הוא זמנה ביום? מצותה שיתחיל לקרות קודם הנץ החמה…',
     at=tm('rambam', 'Rambam.json', q),
     why='הרמב״ם פוסק כוותיקין לכתחילה, ואת סוף הזמן — עד שלוש שעות, כרבי יהושע.')
q = 'מאימתי זמנה משיראה חבירו הרגיל עמו קצת מרחוק ד"א ויכירנו ונמשך עד סוף ג\' שעות'
step(era='ראשונים', ref='טור אורח חיים, סימן נח', quote='מאימתי זמנה? משיראה חבירו הרגיל עמו קצת מרחוק ד״א ויכירנו, ונמשך עד סוף ג׳ שעות…',
     at=tm('tur', 'Tur_OC.json', q),
     why='הטור מסדר את ההלכה לפי סדר היום ומחבר את ״אחרים״ שבגמרא לדין: חבר ״הרגיל עמו קצת״.')
q = 'זמן קריאת שמע של שחרית משיראה את חבירו הרגיל עמו קצת ברחוק ד\' אמות ויכירנו ונמשך זמנה עד סוף ג\' שעות'
step(era='אחרונים', ref='שולחן ערוך אורח חיים נח, א', quote='זמן קריאת שמע של שחרית משיראה את חבירו הרגיל עמו קצת ברחוק ד׳ אמות ויכירנו, ונמשך זמנה עד סוף ג׳ שעות, שהוא רביע היום…',
     at=tm('sa', 'SA_OC.json', q),
     why='השולחן ערוך פוסק כלשון הטור, ומוסיף את החשבון: שלוש שעות הן רבע היום.')
q = 'זמן קריאת שמע בלילה משעת יציאת שלשה ככבים קטנים'
step(era='אחרונים', ref='שולחן ערוך אורח חיים רלה, א', quote='זמן קריאת שמע בלילה משעת יציאת שלשה ככבים קטנים…',
     at=tm('sa', 'SA_OC.json', q),
     why='ובערב — מצאת שלושה כוכבים קטנים: אותו זמן שבמשנה, ״משעה שהכהנים נכנסים לאכול בתרומתן״, בלשון של מציאות.')

# כל ציטוט שמוצג — נבדק שוב מול הנוסח
for s in S:
    if s['quote'] and 'tanakh' not in s['at'] and 'mishna' not in s['at']:
        a = s['at']; lines = json.load(open(os.path.join(D, a['map'], 't', a['tr'] + '.json')))['lines']
        for part in re.split(r'…', s['quote']):
            p = norm(part)
            if p and p not in norm(' '.join(lines[max(0,a['li']-3):a['li']+12])): raise SystemExit('ציטוט לא תואם: ' + part)
out = {'id': 'shema', 'title': 'הלכה ממקורה', 'sub': 'זמן קריאת שמע — מהתורה ועד השולחן ערוך',
       'note': 'הציטוטים מהנוסחים שעל המפה (נבדקו בכלי הבנייה); ההסברים בניסוח שלנו.', 'steps': S}
json.dump(out, open(os.path.join(D, 'learn', 'shema.json'), 'w'), ensure_ascii=False, indent=1)
print(len(S), 'שלבים'); [print(' ', s['ref'], s['at']) for s in S]
