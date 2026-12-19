# python3 -I tools/build_rambam.py <dir of Wikisource Mishneh Torah json: "<Sefer>__Mishneh Torah, <Hilchot>.json"> <order json> data/rambam
# משנה תורה לרמב״ם כולו — 14 הספרים (בקשת משולם, 18.12.2026; קודם: ספר אהבה וספר זמנים), בפריסה של הבבלי (tools/flowmap.py):
#   ספר = חטיבה; הלכות = אריח מלא (רוחב קבוע, גובה לפי גודלן, tools/tilemap.py); בתוכו אריח לכל פרק; הלכה = פסקה עם פוליגון.
# הנוסח: ויקיטקסט דרך ספריא (Wikisource Mishneh Torah, CC-BY-SA) — לא תורת אמת 363, שהיא CC-BY-NC.
# הסדר: שדה order באינדקס של ספריא לכל הלכות (schemas/Mishneh_Torah,_<Hilchot>.json), שמור ב-<order json>.
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import flowmap as fm, tilemap
SRC,ORD,OUT=sys.argv[1:4]
def clean(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
R=[r for r in json.load(open(ORD)) if r[1]]; R.sort(key=lambda r:r[1])
secs=[]
for f,order,cats in R:
  book=cats[-1]
  if not secs or secs[-1]['he']!=book.removeprefix('ספר '): secs.append({'he':book.removeprefix('ספר '),'trs':[]})   # בכותרת: ״אהבה״, לא ״ספר אהבה״ (משולם 19.12.2026)
  d=json.load(open(f if os.path.isabs(f) else os.path.join(SRC,os.path.basename(f)))); assert d['license']=='CC-BY-SA',f
  en=f.split('__')[1][:-5].replace('Mishneh Torah, ','').replace(',','').replace(' ','_')
  he=d['heTitle'].replace('משנה תורה, ','')
  W=[]; chs=[]
  for ci,ch in enumerate(d['text']):
    sugs=[]
    hag=en.startswith('Leavened') and ci==8; ordp=en.startswith('The_Order')
    for hi,h in enumerate(ch):
      ws=clean(h).split()
      if not ws: continue
      ix=list(range(len(W),len(W)+len(ws))); W+=[[w,None,k==0,None] for k,w in enumerate(ws)]
      sugs.append({'t':('' if hag or ordp else 'הלכה '+fm.heNum(hi+1)+' · ')+' '.join(ws[:4]).rstrip('.:,')+'…','ix':ix})
    if not sugs: continue
    lab='נוסח ההגדה' if hag else 'פרק '+fm.heNum(ci+1)
    chs.append({'label':lab,'name':' '.join(clean(ch[0]).split()[:4]).rstrip('.:,')+'…' if ch and clean(ch[0]) else '','sugs':sugs})
  # הלכות = לבנה אחת ברוחב החטיבה, והפרקים זורמים בעמודותיה — כל פרק אזור עם פוליגון ושם, הלכה = פסקה
  # (כמו הטור והשו״ע; משולם 13:49 ״הרמב״ם לא מסודר טוב״ — כשכל פרק עמד בנפרד, ל׳ פרקי הלכות שבת הכתיבו לבנה רחבה ושטוחה)
  secs[-1]['trs'].append({'en':en,'he':he,'sd':book,'W':W,'chs':[{'name':'','tiles':chs}]})
  print(book,'·',he,len(chs),'פרקים',len(W),'מילים',flush=True)
nh=sum(len(s['trs']) for s in secs); npk=sum(len(t['chs'][0]['tiles']) for s in secs for t in s['trs'])
meta={'kind':'rambam','title':'משנה תורה לרמב״ם','chHead':'','short':'רמב״ם','hit':'tile','card':'label',
  'desc':f"{len(secs)} ספרים, {nh} הלכות, {npk} פרקים. כל ספר חטיבה, וכל הלכות לבנה אחת; הפרקים זורמים בה, כל פרק עם פוליגון ושם, וכל הלכה פסקה.",
  'source':'משנה תורה לרמב״ם — ויקיטקסט דרך ספריא (Wikisource Mishneh Torah), CC-BY-SA'}
tilemap.SECG=240; tilemap.UGY=140   # רווחים צרים יותר (משולם 14:33: ״אפשר לצמצם רווחים בין הטקסטים״) — החטיבות כאן צרות
tilemap.build(secs,OUT,meta,K=int(os.environ.get('K',8)),AR=float(os.environ.get('AR',1.6)))
