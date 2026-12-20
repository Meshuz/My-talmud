#!/usr/bin/env python3
"""ארון הספרים היהודי על ציר הזמן (משולם, 20.12.2026) → data/shelf.json

כל ספר: מזהה, שם, מחבר, שנים (למניינם; שלילי = לפני הספירה), תחום (שורה בתרשים), חשיבות (1 תמיד מסומן,
3 רק בזום קרוב), ״ניזון מ״ — הספרים שאנחנו יודעים שהוא נשען עליהם ישירות (ידע מקובל, לא ניתוח של הטקסט),
וכתובת במפת המקורות כשהספר כבר ממופה שם בטקסט מלא.

תאריכי המקרא — לפי המסורת (סדר עולם), כמו בציר הזמן של המפה; השאר — המקובל, בקירוב.
הרצה: python3 tools/build_shelf.py   (בודק שכל מקור קיים ושאינו מאוחר מהספר)
"""
import json, os, sys

LANES = [
    ('tnk', 'תנ״ך'),
    ('tal', 'משנה ותלמוד'),
    ('mid', 'מדרש'),
    ('pm',  'פרשנות המקרא'),
    ('pt',  'פרשנות המשנה והתלמוד'),
    ('hl',  'הלכה: ספרי פסיקה'),
    ('nk',  'נושאי כלים'),
    ('sht', 'שאלות ותשובות'),
    ('tf',  'תפילה, פיוט ומנהג'),
    ('mch', 'מחשבה ואמונה'),
    ('kab', 'קבלה'),
    ('mus', 'מוסר'),
    ('has', 'חסידות'),
]

TNK = ['torah', 'neviim', 'ketuvim']
B = []
def b(i, n, a, y0, y1, l, p, s=(), m=None, d=None):
    s = [x for x in s for x in (TNK if x == 'TNK' else [x])]
    e = {'i': i, 'n': n, 'a': a, 'y0': y0, 'y1': y1, 'l': l, 'p': p, 's': s}
    if m: e['m'] = m
    if d: e['d'] = d
    B.append(e)

# ---------- תנ״ך ----------
b('torah', 'תורה', 'משה רבנו', -1312, -1272, 'tnk', 1, [], '#tanakh', 'ניתנה בסיני ובערבות מואב, לפי המסורת')
b('neviim', 'נביאים', 'מיהושע עד מלאכי', -1272, -350, 'tnk', 1, ['torah'], '#tanakh')
b('ketuvim', 'כתובים', 'מדוד ושלמה עד עזרא ואנשי כנסת הגדולה', -870, -312, 'tnk', 1, ['torah', 'neviim'], '#tanakh', 'נחתמו בימי אנשי כנסת הגדולה')

# ---------- משנה ותלמוד ----------
b('mishna', 'משנה', 'רבי יהודה הנשיא', -200, 200, 'tal', 1, ['TNK'], '#mishna', 'תורה שבעל פה מדורות התנאים, נערכה ונחתמה בידי רבי')
b('tosefta', 'תוספתא', 'רבי חייא ורבי אושעיא', 190, 230, 'tal', 2, ['mishna', 'torah'], '#tos')
b('adrn', 'אבות דרבי נתן', 'מסכת חיצונית', 300, 700, 'tal', 3, ['mishna'])
b('yer', 'תלמוד ירושלמי', 'חכמי ארץ ישראל, מרבי יוחנן ואילך', 220, 400, 'tal', 1, ['mishna', 'tosefta', 'sifra', 'TNK'], '#yer')
b('bavli', 'תלמוד בבלי', 'רב אשי ורבינא; הסבוראים', 220, 550, 'tal', 1, ['mishna', 'tosefta', 'sifra', 'sifre', 'mekhilta', 'TNK'], '#bavli')
b('ktanot', 'המסכתות הקטנות', 'סופרים, שמחות, כלה ועוד', 500, 800, 'tal', 3, ['bavli', 'yer'])

# ---------- מדרש ----------
b('seder_olam', 'סדר עולם רבה', 'רבי יוסי בן חלפתא', 140, 170, 'mid', 3, ['TNK'], None, 'הכרונולוגיה של המקרא, שעליה מבוסס המניין ליצירה')
b('mekhilta', 'מכילתא דרבי ישמעאל', 'בית מדרשו של רבי ישמעאל', 200, 250, 'mid', 2, ['torah'], '#mhl')
b('sifra', 'ספרא (תורת כהנים)', 'בית מדרשו של רבי עקיבא', 200, 250, 'mid', 2, ['torah'], '#mhl')
b('sifre', 'ספרי', 'במדבר ודברים', 200, 260, 'mid', 2, ['torah'], '#mhl')
b('br', 'בראשית רבה', 'חכמי ארץ ישראל', 400, 450, 'mid', 1, ['TNK', 'mishna', 'yer'], '#rbh')
b('vr', 'ויקרא רבה', 'חכמי ארץ ישראל', 450, 500, 'mid', 2, ['TNK', 'yer', 'br'], '#rbh')
b('eicha', 'איכה רבה', 'חכמי ארץ ישראל', 450, 550, 'mid', 3, ['TNK', 'yer', 'br'], '#rbh')
b('pdrk', 'פסיקתא דרב כהנא', 'דרשות לחגים ולשבתות מיוחדות', 450, 550, 'mid', 3, ['TNK', 'vr'], '#agd')
b('shir', 'שיר השירים רבה', 'חכמי ארץ ישראל', 550, 650, 'mid', 3, ['TNK', 'br', 'vr', 'pdrk'], '#rbh')
b('tanchuma', 'מדרש תנחומא', 'ילמדנו; על שם רבי תנחומא', 500, 850, 'mid', 2, ['TNK', 'br', 'vr', 'pdrk'], '#agd')
b('psr', 'פסיקתא רבתי', '', 600, 900, 'mid', 3, ['pdrk', 'tanchuma'], '#agd')
b('pdre', 'פרקי דרבי אליעזר', 'מיוחס לרבי אליעזר בן הורקנוס', 750, 850, 'mid', 2, ['TNK', 'br', 'bavli', 'seder_olam'], '#agd')
b('dvr', 'דברים רבה', '', 800, 900, 'mid', 3, ['tanchuma'], '#rbh')
b('tdbe', 'תנא דבי אליהו', '', 850, 1000, 'mid', 3, ['TNK', 'bavli'], '#agd')
b('shr', 'שמות רבה', '', 950, 1100, 'mid', 3, ['tanchuma'], '#rbh')
b('bmr', 'במדבר רבה', '', 1100, 1200, 'mid', 3, ['tanchuma'], '#rbh')
b('ys', 'ילקוט שמעוני', 'רבי שמעון הדרשן', 1240, 1280, 'mid', 2, ['TNK', 'mekhilta', 'sifra', 'sifre', 'br', 'vr', 'pdrk', 'tanchuma', 'pdre', 'seder_olam', 'bavli', 'yer'])
b('mhg', 'מדרש הגדול', 'רבי דוד העדני (תימן)', 1300, 1350, 'mid', 3, ['torah', 'mekhilta', 'sifra', 'sifre', 'br', 'tanchuma', 'bavli', 'rambam_mt'])
b('ein_yaakov', 'עין יעקב', 'רבי יעקב אבן חביב', 1500, 1516, 'mid', 2, ['bavli', 'rashi_s'], None, 'כל האגדות שבבבלי, עם פירושים')
b('sefer_haaggada', 'ספר האגדה', 'ביאליק ורבניצקי', 1908, 1911, 'mid', 3, ['bavli', 'yer', 'br', 'vr', 'tanchuma'])

# ---------- פרשנות המקרא ----------
b('yonatan', 'תרגום יונתן לנביאים', 'יונתן בן עוזיאל, תלמיד הלל', -30, 0, 'pm', 3, ['neviim'])
b('onkelos', 'תרגום אונקלוס', 'אונקלוס הגר', 100, 150, 'pm', 2, ['torah'])
b('saadia_tafsir', 'תפסיר רס״ג', 'רב סעדיה גאון', 920, 942, 'pm', 3, ['torah', 'onkelos'], None, 'תרגום התורה לערבית ופירוש')
b('rashi_t', 'רש״י על התורה', 'רבי שלמה יצחקי, טרואה', 1070, 1105, 'pm', 1, ['TNK', 'onkelos', 'mekhilta', 'sifra', 'sifre', 'br', 'vr', 'tanchuma', 'pdre', 'bavli'])
b('rashbam', 'רשב״ם על התורה', 'רבי שמואל בן מאיר, נכד רש״י', 1130, 1158, 'pm', 3, ['torah', 'rashi_t'])
b('ibn_ezra', 'אבן עזרא על התורה', 'רבי אברהם אבן עזרא', 1140, 1164, 'pm', 2, ['TNK', 'onkelos', 'saadia_tafsir'])
b('radak', 'רד״ק', 'רבי דוד קמחי, נרבונה', 1200, 1235, 'pm', 2, ['neviim', 'ketuvim', 'yonatan', 'rashi_t', 'ibn_ezra', 'br'])
b('ramban_t', 'רמב״ן על התורה', 'רבי משה בן נחמן', 1250, 1270, 'pm', 1, ['torah', 'onkelos', 'rashi_t', 'ibn_ezra', 'mekhilta', 'sifra', 'sifre', 'br', 'bavli', 'yer', 'moreh', 'bahir'])
b('bachya', 'רבנו בחיי על התורה', 'רבי בחיי בן אשר', 1291, 1291, 'pm', 3, ['torah', 'rashi_t', 'ibn_ezra', 'ramban_t', 'moreh', 'zohar'], None, 'מהראשונים שמביאים קטעים מהזוהר')
b('abarbanel', 'אברבנאל', 'דון יצחק אברבנאל', 1483, 1508, 'pm', 2, ['TNK', 'rashi_t', 'ibn_ezra', 'radak', 'ramban_t', 'moreh'])
b('mizrachi', 'ספר המזרחי', 'רבי אליהו מזרחי', 1500, 1526, 'pm', 3, ['rashi_t', 'ramban_t'], None, 'פירוש על רש״י')
b('sforno', 'ספורנו', 'רבי עובדיה ספורנו', 1535, 1550, 'pm', 3, ['torah', 'rashi_t', 'ibn_ezra', 'ramban_t', 'moreh'])
b('gur_arye', 'גור אריה', 'המהר״ל מפראג', 1578, 1578, 'pm', 3, ['rashi_t', 'mizrachi'])
b('kli_yakar', 'כלי יקר', 'רבי שלמה אפרים מלונטשיץ', 1602, 1602, 'pm', 3, ['torah', 'rashi_t', 'ramban_t', 'br', 'bavli'])
b('or_hachaim', 'אור החיים', 'רבי חיים בן עטר', 1742, 1742, 'pm', 2, ['torah', 'rashi_t', 'ramban_t', 'bavli', 'zohar', 'etz_chaim'])
b('metzudot', 'מצודת דוד ומצודת ציון', 'רבי דוד ורבי יחיאל הלל אלטשולר', 1753, 1780, 'pm', 3, ['neviim', 'ketuvim', 'rashi_t', 'radak'])
b('malbim', 'מלבי״ם', 'רבי מאיר לייבוש וייסר', 1845, 1876, 'pm', 2, ['TNK', 'mekhilta', 'sifra', 'sifre', 'rashi_t', 'ibn_ezra', 'ramban_t', 'abarbanel'])
b('hirsch', 'פירוש רש״ר הירש', 'רבי שמשון רפאל הירש', 1867, 1878, 'pm', 3, ['torah', 'mekhilta', 'sifra', 'sifre', 'bavli', 'rashi_t'])
b('haamek', 'העמק דבר', 'רבי נפתלי צבי יהודה ברלין (הנצי״ב)', 1879, 1880, 'pm', 3, ['torah', 'mekhilta', 'sifra', 'sifre', 'bavli', 'sheiltot'])

# ---------- פרשנות המשנה והתלמוד ----------
b('rgershom', 'פירוש רבנו גרשום', 'רבנו גרשום מאור הגולה ובית מדרשו', 1000, 1040, 'pt', 3, ['bavli'])
b('rch', 'פירוש רבנו חננאל', 'רבנו חננאל בן חושיאל, קירואן', 1030, 1055, 'pt', 3, ['bavli', 'yer', 'sheiltot', 'bhg', 'geonim'])
b('rashi_s', 'רש״י על הש״ס', 'רבי שלמה יצחקי, טרואה', 1070, 1105, 'pt', 1, ['bavli', 'mishna', 'rgershom'])
b('aruch', 'הערוך', 'רבי נתן מרומי', 1090, 1101, 'pt', 3, ['bavli', 'yer', 'rch', 'geonim'], None, 'מילון התלמוד והמדרשים')
b('tosafot', 'תוספות', 'בעלי התוספות: רבנו תם, ר״י הזקן ותלמידיהם', 1130, 1300, 'pt', 1, ['bavli', 'rashi_s', 'yer', 'rch', 'aruch'])
b('rambam_pm', 'פירוש המשנה לרמב״ם', 'הרמב״ם', 1161, 1168, 'pt', 2, ['mishna', 'tosefta', 'bavli', 'yer', 'rif', 'rch'], None, 'בערבית; בהקדמה לפרק חלק — שלושה עשר העיקרים')
b('rash', 'ר״ש משאנץ על המשנה', 'רבי שמשון משאנץ', 1190, 1214, 'pt', 3, ['mishna', 'tosefta', 'yer', 'sifra'])
b('ramban_chid', 'חידושי הרמב״ן', 'רבי משה בן נחמן', 1230, 1265, 'pt', 2, ['bavli', 'yer', 'rashi_s', 'tosafot', 'rif', 'rch'])
b('meiri', 'בית הבחירה', 'רבי מנחם המאירי', 1287, 1315, 'pt', 3, ['bavli', 'yer', 'rashi_s', 'tosafot', 'rif', 'rambam_mt', 'raavad'])
b('rashba', 'חידושי הרשב״א', 'רבי שלמה בן אדרת', 1280, 1310, 'pt', 2, ['bavli', 'rashi_s', 'tosafot', 'ramban_chid', 'rif', 'rambam_mt'])
b('ritva', 'חידושי הריטב״א', 'רבי יום טוב אשבילי', 1300, 1330, 'pt', 3, ['bavli', 'rashi_s', 'tosafot', 'ramban_chid', 'rashba'])
b('ran', 'הר״ן', 'רבנו ניסים גירונדי', 1340, 1375, 'pt', 2, ['rif', 'bavli', 'rashi_s', 'tosafot', 'ramban_chid', 'rashba'])
b('bartenura', 'ברטנורא על המשנה', 'רבי עובדיה מברטנורא', 1487, 1500, 'pt', 2, ['mishna', 'rashi_s', 'rambam_pm', 'rash'])
b('shita', 'שיטה מקובצת', 'רבי בצלאל אשכנזי', 1560, 1590, 'pt', 3, ['bavli', 'rashi_s', 'tosafot', 'ramban_chid', 'rashba', 'ritva'])
b('maharsha', 'מהרש״א', 'רבי שמואל אליעזר אידלס', 1612, 1631, 'pt', 2, ['bavli', 'rashi_s', 'tosafot'])
b('tyt', 'תוספות יום טוב', 'רבי יום טוב ליפמן הלר', 1614, 1617, 'pt', 3, ['mishna', 'bartenura', 'rambam_pm', 'bavli', 'yer'])
b('pnei', 'פני יהושע', 'רבי יעקב יהושע פלק', 1739, 1756, 'pt', 3, ['bavli', 'rashi_s', 'tosafot', 'maharsha'])
b('rae', 'גליון הש״ס ותוספות רע״א', 'רבי עקיבא איגר', 1820, 1837, 'pt', 3, ['bavli', 'mishna', 'tosafot', 'sa'])
b('tiferet', 'תפארת ישראל', 'רבי ישראל ליפשיץ', 1830, 1850, 'pt', 3, ['mishna', 'bartenura', 'tyt'])
b('rchaim', 'חידושי רבי חיים הלוי', 'רבי חיים סולובייצ׳יק מבריסק', 1890, 1918, 'pt', 3, ['rambam_mt', 'bavli', 'raavad'], None, 'דרך הלימוד הבריסקאית, על הרמב״ם')
b('steinsaltz', 'מהדורת שטיינזלץ', 'הרב עדין אבן ישראל (שטיינזלץ)', 1965, 2010, 'pt', 3, ['bavli', 'rashi_s', 'tosafot'])

# ---------- הלכה ----------
b('sheiltot', 'שאילתות דרב אחאי', 'רב אחאי משבחא', 740, 760, 'hl', 3, ['bavli', 'torah'])
b('hp', 'הלכות פסוקות', 'רב יהודאי גאון ובית מדרשו', 750, 770, 'hl', 3, ['bavli'])
b('bhg', 'הלכות גדולות (בה״ג)', 'מיוחס לרבי שמעון קיירא', 820, 830, 'hl', 2, ['bavli', 'yer', 'hp', 'sheiltot'], None, 'בראשו — מניין המצוות הראשון')
b('rif', 'הלכות הרי״ף', 'רבי יצחק אלפסי', 1060, 1103, 'hl', 1, ['bavli', 'yer', 'bhg', 'geonim', 'rch'])
b('rambam_shm', 'ספר המצוות לרמב״ם', 'הרמב״ם', 1168, 1170, 'hl', 2, ['torah', 'mekhilta', 'sifra', 'sifre', 'bavli', 'bhg'], '#shm', 'נכתב בערבית; משיג על מניין בה״ג')
b('rambam_mt', 'משנה תורה', 'הרמב״ם, רבי משה בן מימון', 1168, 1180, 'hl', 1, ['TNK', 'mishna', 'tosefta', 'mekhilta', 'sifra', 'sifre', 'bavli', 'yer', 'geonim', 'rif', 'rambam_pm', 'rambam_shm'], '#rambam')
b('semag', 'סמ״ג', 'רבי משה מקוצי', 1240, 1250, 'hl', 3, ['torah', 'bavli', 'rif', 'rashi_s', 'tosafot', 'rambam_mt', 'rambam_shm'])
b('chinuch', 'ספר החינוך', 'מיוחס לרבי אהרן הלוי מברצלונה', 1280, 1300, 'hl', 2, ['torah', 'bavli', 'rambam_shm', 'rambam_mt', 'ramban_t'])
b('mordechai', 'המרדכי', 'רבי מרדכי בן הלל', 1290, 1298, 'hl', 3, ['bavli', 'rif', 'rashi_s', 'tosafot'])
b('rosh', 'הלכות הרא״ש', 'רבנו אשר בן יחיאל', 1300, 1327, 'hl', 1, ['bavli', 'yer', 'rif', 'tosafot', 'rambam_mt'])
b('tur', 'ארבעה טורים', 'רבי יעקב בן הרא״ש', 1320, 1340, 'hl', 1, ['rosh', 'rif', 'rambam_mt', 'tosafot', 'geonim', 'rashba_resp', 'mordechai'], '#tur')
b('sa', 'שולחן ערוך', 'רבי יוסף קארו', 1555, 1565, 'hl', 1, ['bet_yosef', 'rif', 'rambam_mt', 'rosh', 'tur'], '#sa', 'פוסק כרוב שלושת עמודי ההוראה: הרי״ף, הרמב״ם והרא״ש')
b('rema', 'המפה — הגהות הרמ״א', 'רבי משה איסרליש, קרקוב', 1569, 1571, 'hl', 1, ['sa', 'darkei_moshe', 'mordechai', 'trumat', 'maharil'], '#sa', 'מנהג אשכנז על השולחן ערוך')
b('levush', 'הלבוש', 'רבי מרדכי יפה', 1590, 1604, 'hl', 3, ['tur', 'sa', 'rema'])
b('sharav', 'שולחן ערוך הרב', 'רבי שניאור זלמן מלאדי', 1771, 1800, 'hl', 2, ['sa', 'rema', 'magen_avraham', 'taz', 'shach', 'zohar', 'etz_chaim'])
b('chayei_adam', 'חיי אדם', 'רבי אברהם דנציג', 1810, 1810, 'hl', 3, ['sa', 'rema', 'magen_avraham', 'taz', 'gra'])
b('kitzur', 'קיצור שולחן ערוך', 'רבי שלמה גנצפריד', 1864, 1864, 'hl', 2, ['sa', 'rema', 'magen_avraham', 'chayei_adam', 'sharav'])
b('chafetz', 'חפץ חיים', 'רבי ישראל מאיר הכהן מראדין', 1873, 1873, 'hl', 1, ['TNK', 'sifra', 'sifre', 'yer', 'bavli', 'rambam_mt', 'rambam_shm', 'semag', 'shaarei_teshuva', 'zohar'], None, 'הלכות לשון הרע ורכילות; בבאר מים חיים — מקורות כל הלכה')
b('aruch_hashulchan', 'ערוך השולחן', 'רבי יחיאל מיכל אפשטיין', 1884, 1907, 'hl', 2, ['tur', 'sa', 'rema', 'bavli', 'yer', 'rambam_mt', 'magen_avraham', 'taz'])
b('mb', 'משנה ברורה', 'רבי ישראל מאיר הכהן (החפץ חיים)', 1884, 1907, 'hl', 1, ['sa', 'rema', 'magen_avraham', 'taz', 'pri_megadim', 'gra', 'chayei_adam', 'sharav'])
b('ben_ish_chai', 'בן איש חי', 'רבי יוסף חיים מבגדאד', 1898, 1898, 'hl', 2, ['sa', 'bavli', 'zohar', 'etz_chaim', 'magen_avraham'])
b('chazon_ish', 'חזון איש', 'רבי אברהם ישעיהו קרליץ', 1911, 1953, 'hl', 2, ['bavli', 'yer', 'mishna', 'tosefta', 'rambam_mt', 'sa', 'mb'])
b('ssk', 'שמירת שבת כהלכתה', 'רבי יהושע ישעיה נויבירט', 1965, 1979, 'hl', 3, ['sa', 'mb', 'chazon_ish'])
b('yalkut_yosef', 'ילקוט יוסף', 'רבי יצחק יוסף', 1985, 2010, 'hl', 3, ['sa', 'yabia', 'kaf_hachaim'])

# ---------- נושאי כלים ----------
b('raavad', 'השגות הראב״ד', 'רבי אברהם בן דוד, פושקיירא', 1190, 1198, 'nk', 2, ['rambam_mt', 'bavli', 'yer', 'rif'])
b('maggid_mishne', 'מגיד משנה', 'רבי וידאל די טולושא', 1360, 1370, 'nk', 3, ['rambam_mt', 'raavad', 'bavli', 'ramban_chid', 'rashba'])
b('bet_yosef', 'בית יוסף', 'רבי יוסף קארו', 1522, 1555, 'nk', 1, ['tur', 'rif', 'rambam_mt', 'rosh', 'rashba', 'ran', 'mordechai', 'maggid_mishne', 'trumat', 'zohar'], None, 'פירוש על הטור ומקורות כל דין')
b('darkei_moshe', 'דרכי משה', 'הרמ״א', 1550, 1570, 'nk', 3, ['tur', 'bet_yosef', 'mordechai', 'trumat', 'maharil'])
b('kesef_mishne', 'כסף משנה', 'רבי יוסף קארו', 1566, 1574, 'nk', 3, ['rambam_mt', 'maggid_mishne', 'raavad'])
b('sma', 'סמ״ע', 'רבי יהושע פלק', 1614, 1614, 'nk', 3, ['sa', 'rema', 'tur'])
b('bach', 'בית חדש (ב״ח)', 'רבי יואל סירקיש', 1631, 1640, 'nk', 3, ['tur', 'bet_yosef', 'darkei_moshe', 'rosh', 'mordechai'])
b('shach', 'שפתי כהן (ש״ך)', 'רבי שבתי הכהן', 1646, 1663, 'nk', 2, ['sa', 'rema', 'bach'])
b('taz', 'טורי זהב (ט״ז)', 'רבי דוד הלוי סגל', 1646, 1692, 'nk', 2, ['sa', 'rema', 'bach'])
b('magen_avraham', 'מגן אברהם', 'רבי אברהם גומבינר', 1671, 1692, 'nk', 2, ['sa', 'rema', 'levush', 'bach', 'zohar', 'etz_chaim'])
b('pri_megadim', 'פרי מגדים', 'רבי יוסף תאומים', 1753, 1787, 'nk', 3, ['sa', 'taz', 'magen_avraham'])
b('gra', 'ביאור הגר״א', 'הגאון רבי אליהו מווילנא', 1760, 1797, 'nk', 2, ['sa', 'rema', 'bavli', 'yer', 'tosefta', 'sifra', 'zohar'])
b('ketzot', 'קצות החושן', 'רבי אריה לייב הלר', 1788, 1796, 'nk', 3, ['sa', 'sma', 'shach', 'bavli'])
b('netivot', 'נתיבות המשפט', 'רבי יעקב לורברבוים מליסא', 1809, 1816, 'nk', 3, ['sa', 'ketzot', 'sma', 'shach'])
b('minchat_chinuch', 'מנחת חינוך', 'רבי יוסף באב״ד', 1869, 1869, 'nk', 3, ['chinuch', 'rambam_mt', 'bavli'])
b('kaf_hachaim', 'כף החיים', 'רבי יעקב חיים סופר', 1905, 1929, 'nk', 3, ['sa', 'magen_avraham', 'ben_ish_chai', 'zohar', 'etz_chaim', 'mb'])

# ---------- שאלות ותשובות ----------
b('geonim', 'תשובות הגאונים', 'ראשי הישיבות בסורא ובפומבדיתא', 700, 1038, 'sht', 2, ['bavli', 'yer'])
b('sherira', 'אגרת רב שרירא גאון', 'רב שרירא גאון', 987, 987, 'sht', 3, ['mishna', 'tosefta', 'bavli', 'geonim'], None, 'תשובה לקהל קירואן: איך נכתבו המשנה והתלמוד')
b('rashba_resp', 'שו״ת הרשב״א', 'רבי שלמה בן אדרת', 1270, 1310, 'sht', 2, ['bavli', 'rif', 'rambam_mt', 'ramban_chid'])
b('rivash', 'שו״ת הריב״ש', 'רבי יצחק בר ששת', 1370, 1408, 'sht', 3, ['bavli', 'rambam_mt', 'rashba_resp', 'ran'])
b('trumat', 'תרומת הדשן', 'רבי ישראל איסרליין', 1450, 1460, 'sht', 3, ['bavli', 'tosafot', 'mordechai', 'tur', 'maharil'])
b('shaagat', 'שאגת אריה', 'רבי אריה לייב גינצבורג', 1755, 1755, 'sht', 3, ['bavli', 'yer', 'rambam_mt', 'rosh'])
b('noda', 'נודע ביהודה', 'רבי יחזקאל לנדא', 1776, 1811, 'sht', 2, ['bavli', 'rambam_mt', 'sa', 'shach', 'magen_avraham'])
b('chatam_sofer', 'שו״ת חתם סופר', 'רבי משה סופר, פרשבורג', 1810, 1839, 'sht', 2, ['bavli', 'rambam_mt', 'sa', 'rema', 'magen_avraham', 'noda'])
b('igrot_moshe', 'אגרות משה', 'רבי משה פיינשטיין', 1959, 1986, 'sht', 2, ['bavli', 'rambam_mt', 'sa', 'rema', 'shach', 'mb'])
b('yabia', 'יביע אומר', 'רבי עובדיה יוסף', 1954, 2004, 'sht', 2, ['sa', 'bet_yosef', 'rambam_mt', 'ben_ish_chai', 'kaf_hachaim', 'mb'])

# ---------- תפילה, פיוט ומנהג ----------
b('haggada', 'הגדה של פסח', 'נוסח מדורות התנאים עד הגאונים', 200, 860, 'tf', 2, ['mishna', 'mekhilta', 'sifre', 'bavli', 'TNK'])
b('kalir', 'פיוטי הקליר', 'רבי אלעזר הקליר', 570, 640, 'tf', 3, ['TNK', 'br', 'vr', 'pdrk'])
b('amram', 'סדר רב עמרם גאון', 'רב עמרם גאון', 860, 875, 'tf', 2, ['bavli', 'yer', 'geonim'], None, 'הסידור השלם הראשון')
b('siddur_rasag', 'סידור רס״ג', 'רב סעדיה גאון', 930, 940, 'tf', 3, ['bavli', 'amram'])
b('vitry', 'מחזור ויטרי', 'רבי שמחה מוויטרי, תלמיד רש״י', 1100, 1105, 'tf', 3, ['amram', 'rashi_s', 'bavli'])
b('avudraham', 'ספר אבודרהם', 'רבי דוד אבודרהם, סביליה', 1340, 1340, 'tf', 3, ['bavli', 'yer', 'amram', 'tur'])
b('maharil', 'מנהגי מהרי״ל', 'רבי יעקב מולין', 1400, 1427, 'tf', 3, ['bavli', 'tosafot', 'mordechai', 'vitry'])

# ---------- מחשבה ואמונה ----------
b('emunot', 'אמונות ודעות', 'רב סעדיה גאון', 933, 933, 'mch', 2, ['TNK', 'bavli'])
b('kuzari', 'הכוזרי', 'רבי יהודה הלוי', 1130, 1140, 'mch', 1, ['TNK', 'bavli', 'emunot', 'sefer_yetzira'])
b('moreh', 'מורה נבוכים', 'הרמב״ם', 1185, 1190, 'mch', 1, ['TNK', 'onkelos', 'bavli', 'br', 'pdre', 'emunot'])
b('or_hashem', 'אור ה׳', 'רבי חסדאי קרשקש', 1405, 1410, 'mch', 3, ['moreh', 'TNK'])
b('ikkarim', 'ספר העיקרים', 'רבי יוסף אלבו', 1425, 1425, 'mch', 3, ['moreh', 'kuzari', 'emunot', 'rambam_pm', 'or_hashem'])
b('maharal', 'ספרי המהר״ל', 'רבי יהודה ליווא בן בצלאל, פראג', 1582, 1600, 'mch', 2, ['TNK', 'bavli', 'br', 'tanchuma', 'rashi_t'], None, 'גבורות ה׳, נצח ישראל, תפארת ישראל, נתיבות עולם')
b('derech_hashem', 'דרך ה׳', 'רבי משה חיים לוצאטו (הרמח״ל)', 1735, 1740, 'mch', 3, ['TNK', 'bavli', 'zohar', 'etz_chaim'])
b('nefesh_hachaim', 'נפש החיים', 'רבי חיים מוולוז׳ין, תלמיד הגר״א', 1824, 1824, 'mch', 2, ['TNK', 'bavli', 'zohar', 'etz_chaim'])
b('orot', 'אורות', 'הרב אברהם יצחק הכהן קוק', 1920, 1920, 'mch', 2, ['TNK', 'kuzari', 'maharal', 'zohar', 'etz_chaim'])
b('ish_hahalacha', 'איש ההלכה', 'הרב יוסף דב סולובייצ׳יק', 1944, 1944, 'mch', 3, ['rambam_mt', 'moreh', 'bavli', 'rchaim'])

# ---------- קבלה ----------
b('sefer_yetzira', 'ספר יצירה', 'מיוחס לאברהם אבינו; נכתב בימי התנאים או אחריהם', 200, 600, 'kab', 2, ['torah'])
b('heichalot', 'ספרות ההיכלות', 'יורדי המרכבה', 300, 800, 'kab', 3, ['neviim', 'mishna'])
b('bahir', 'ספר הבהיר', 'מיוחס לרבי נחוניה בן הקנה; הופיע בפרובנס', 1170, 1180, 'kab', 2, ['TNK', 'sefer_yetzira', 'br'])
b('zohar', 'ספר הזוהר', 'מיוחס לרבי שמעון בר יוחאי; הופיע בספרד', 1280, 1295, 'kab', 1, ['TNK', 'br', 'vr', 'pdre', 'bavli', 'sefer_yetzira', 'bahir', 'heichalot'], '#zhr', 'התגלה ונפוץ בידי רבי משה די ליאון')
b('shaarei_ora', 'שערי אורה', 'רבי יוסף ג׳יקטיליה', 1290, 1293, 'kab', 3, ['bahir', 'zohar'])
b('pardes', 'פרדס רימונים', 'רבי משה קורדובירו (הרמ״ק), צפת', 1548, 1548, 'kab', 2, ['zohar', 'bahir', 'sefer_yetzira', 'shaarei_ora'])
b('etz_chaim', 'עץ חיים — כתבי האר״י', 'רבי חיים ויטאל מפי האר״י', 1572, 1620, 'kab', 1, ['zohar', 'sefer_yetzira', 'pardes'])
b('klach', 'קל״ח פתחי חכמה', 'הרמח״ל', 1730, 1736, 'kab', 3, ['zohar', 'etz_chaim'])
b('sulam', 'פירוש הסולם', 'רבי יהודה אשלג (בעל הסולם)', 1945, 1953, 'kab', 3, ['zohar', 'etz_chaim'])

# ---------- מוסר ----------
b('chovot', 'חובות הלבבות', 'רבנו בחיי אבן פקודה', 1070, 1090, 'mus', 1, ['TNK', 'bavli', 'emunot'])
b('sefer_chasidim', 'ספר חסידים', 'רבי יהודה החסיד', 1200, 1217, 'mus', 2, ['TNK', 'bavli'])
b('shaarei_teshuva', 'שערי תשובה', 'רבנו יונה גירונדי', 1250, 1263, 'mus', 2, ['TNK', 'bavli', 'chovot', 'rambam_mt'])
b('orchot', 'אורחות צדיקים', 'מחבר לא ידוע', 1400, 1450, 'mus', 3, ['sefer_chasidim', 'chovot', 'shaarei_teshuva'])
b('tomer', 'תומר דבורה', 'הרמ״ק', 1550, 1570, 'mus', 3, ['neviim', 'zohar', 'pardes'])
b('reshit', 'ראשית חכמה', 'רבי אליהו די וידאש', 1575, 1575, 'mus', 2, ['zohar', 'pardes', 'bavli', 'shaarei_teshuva', 'chovot'])
b('shla', 'של״ה — שני לוחות הברית', 'רבי ישעיה הלוי הורוביץ', 1620, 1630, 'mus', 2, ['TNK', 'bavli', 'zohar', 'pardes', 'maharal', 'sa'])
b('mesilat', 'מסילת ישרים', 'רבי משה חיים לוצאטו (הרמח״ל)', 1740, 1740, 'mus', 1, ['TNK', 'bavli', 'chovot', 'shaarei_teshuva'], None, 'בנוי על סולם המעלות של רבי פנחס בן יאיר')
b('or_israel', 'אור ישראל', 'רבי ישראל סלנטר', 1858, 1900, 'mus', 3, ['bavli', 'chovot', 'shaarei_teshuva', 'mesilat'], None, 'אגרות תנועת המוסר')
b('shmirat_halashon', 'שמירת הלשון', 'רבי ישראל מאיר הכהן (החפץ חיים)', 1876, 1876, 'mus', 3, ['chafetz', 'TNK', 'bavli', 'vr', 'tanchuma', 'zohar', 'shaarei_teshuva'])

# ---------- חסידות ----------
b('toldot', 'תולדות יעקב יוסף', 'רבי יעקב יוסף מפולנאה, תלמיד הבעש״ט', 1780, 1780, 'has', 2, ['TNK', 'bavli', 'zohar', 'etz_chaim', 'reshit', 'shla'], None, 'הספר הראשון של תורת הבעש״ט')
b('maggid_mez', 'מגיד דבריו ליעקב', 'המגיד ממזריטש, רבי דב בער', 1781, 1781, 'has', 3, ['TNK', 'zohar', 'etz_chaim'])
b('noam', 'נועם אלימלך', 'רבי אלימלך מליז׳נסק', 1788, 1788, 'has', 3, ['torah', 'maggid_mez', 'zohar'])
b('tanya', 'התניא', 'רבי שניאור זלמן מלאדי', 1796, 1797, 'has', 1, ['TNK', 'bavli', 'zohar', 'etz_chaim', 'maggid_mez', 'reshit', 'shla'])
b('kedushat_levi', 'קדושת לוי', 'רבי לוי יצחק מברדיצ׳ב', 1798, 1811, 'has', 3, ['torah', 'rashi_t', 'bavli', 'zohar', 'maggid_mez'])
b('likutei', 'ליקוטי מוהר״ן', 'רבי נחמן מברסלב', 1808, 1811, 'has', 2, ['TNK', 'bavli', 'zohar', 'etz_chaim'])
b('mei_hashiloach', 'מי השילוח', 'רבי מרדכי יוסף ליינר מאיזביצא', 1860, 1860, 'has', 3, ['torah', 'bavli', 'zohar'])
b('sfat_emet', 'שפת אמת', 'רבי יהודה אריה לייב אלתר מגור', 1905, 1908, 'has', 2, ['torah', 'br', 'tanchuma', 'bavli', 'zohar', 'maharal'])
b('netivot_shalom', 'נתיבות שלום', 'רבי שלום נח ברזובסקי מסלונים', 1982, 1995, 'has', 3, ['torah', 'zohar', 'toldot', 'noam', 'sfat_emet'])


def main():
    ids = {e['i'] for e in B}
    lanes = {k for k, _ in LANES}
    bad = 0
    if len(ids) != len(B):
        print('כפילות במזהים'); bad = 1
    by = {e['i']: e for e in B}
    for e in B:
        if e['l'] not in lanes: print('תחום לא ידוע', e['i']); bad = 1
        for s in e['s']:
            if s not in ids: print('מקור חסר', e['i'], '←', s); bad = 1
            elif by[s]['y0'] > e['y1']: print('מקור מאוחר', e['i'], '←', s); bad = 1
    if bad: sys.exit(1)
    out = os.path.join(os.path.dirname(__file__), '..', 'data', 'shelf.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'lanes': [{'k': k, 'he': h} for k, h in LANES], 'books': B}, f, ensure_ascii=False, separators=(',', ':'))
    print(len(B), 'ספרים,', sum(len(e['s']) for e in B), 'קישורים')

main()
