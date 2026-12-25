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
# פרקים שחסרים, או שחסרה בהם הלכה, בייצוא של ספריא — מוויקיטקסט עצמו, מהנוסח המסומן שם ״דפוס״ (25.12.2026).
#   הקבצים: tools/rambam_wikisource/<שם> = הדף בקוד ויקי (index.php?action=raw); הפרק כולו מוחלף, כדי שיהיה מנוסח אחד.
WS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'rambam_wikisource')
FIX={('Vows',c):f'nedarim{c}' for c in (2,3,4,5,6,7,9,10,11,12,13)}
FIX.update({('Creditor_and_Debtor',27):'malve27',('Levirate_Marriage_and_Release',4):'yibum4',('Virgin_Maiden',3):'naara3',
  ('Damages_to_Property',8):'mamon8',('Substitution',4):'temura4',('Divorce',11):'gerushin11',
  ('One_Who_Injures_a_Person_or_Property',5):'hovel5',('Other_Sources_of_Defilement',5):'avot5'})
GEM=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400]))
def ws_chapter(name):
  t=open(os.path.join(WS,name)).read().split('==הגהה==')[0]; out={}
  for m in re.finditer(r'<קטע התחלה\s*=\s*"?([א-ת]+) דפוס"?\s*/>(.*?)<קטע סוף',t,re.S):
    s=re.sub(r'\{\{[^{}]*\}\}',' ',m.group(2)); s=re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',s)
    out[sum(GEM[c] for c in m.group(1))]=clean(re.sub(r"'{2,3}",'',s))
  assert sorted(out)==list(range(1,len(out)+1)) and all(out.values()),name
  return [out[i] for i in sorted(out)]
secs=[]; used=set()
for f,order,cats in R:
  book=cats[-1]
  if not secs or secs[-1]['he']!=book.removeprefix('ספר '): secs.append({'he':book.removeprefix('ספר '),'trs':[]})   # בכותרת: ״אהבה״, לא ״ספר אהבה״ (משולם 19.12.2026)
  d=json.load(open(f if os.path.isabs(f) else os.path.join(SRC,os.path.basename(f)))); assert d['license']=='CC-BY-SA',f
  en=f.split('__')[1][:-5].replace('Mishneh Torah, ','').replace(',','').replace(' ','_')
  he=d['heTitle'].replace('משנה תורה, ','')
  for (e,c),name in FIX.items():
    if e==en: d['text'][c-1:c]=[ws_chapter(name)]; used.add((e,c)); assert len(d['text'])>=c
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
assert used==set(FIX),set(FIX)-used
nh=sum(len(s['trs']) for s in secs); npk=sum(len(t['chs'][0]['tiles']) for s in secs for t in s['trs'])
meta={'kind':'rambam','title':'משנה תורה לרמב״ם','chHead':'','short':'רמב״ם','hit':'tile','card':'label',
  'desc':f"{len(secs)} ספרים, {nh} הלכות, {npk} פרקים. כל ספר חטיבה, וכל הלכות לבנה אחת; הפרקים זורמים בה, כל פרק עם פוליגון ושם, וכל הלכה פסקה.",
  'source':'משנה תורה לרמב״ם — ויקיטקסט דרך ספריא (Wikisource Mishneh Torah), CC-BY-SA'}
tilemap.SECG=240; tilemap.UGY=140   # רווחים צרים יותר (משולם 14:33: ״אפשר לצמצם רווחים בין הטקסטים״) — החטיבות כאן צרות
tilemap.build(secs,OUT,meta,K=int(os.environ.get('K',8)),AR=float(os.environ.get('AR',1.6)))
