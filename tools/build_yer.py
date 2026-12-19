# python3 -I tools/build_yer.py <dir of "<Seder>__Jerusalem Talmud <X>.json"> data/yer
# מפת התלמוד הירושלמי (בקשת משולם, 18.12.2026: ״בדומה לתלמוד הבבלי״), בפריסה של הבבלי (tools/tilemap.py — אריח מלא לכל מסכת):
#   ארבע חטיבות שוות גובה — זרעים · מועד · נשים · נזיקין וטהרות (בטהרות יש ירושלמי רק לנדה);
#   מסכת = יחידה; פרק = ״פרק״ בגובה אחיד (H0), זורם בשורות; הלכה = אריח (״הלכה א׳״ + מילות הפתיחה של המשנה);
#   בתוך ההלכה: המשנה (תג m) ואחריה הסוגיות = הפסקאות של המהדורה (פסקה קצרה מ-40 מילים מצטרפת לקודמת).
#   שם הפרק — כמו במשנה (data/chapters.json, מוויקיפדיה), אחרת מילות הפתיחה.
# הנוסח: דפוס ונציה רפ״ג (Venice Edition, ספריא; מקור: הספרייה הלאומית; הרישיון שם ״unknown״ — דפוס מ-1523).
#   לא מהדורת גוגנהיימר (זכויות שמורות) ולא William Davidson (CC-BY-NC).
# אין במהדורה סימני דפים, ולכן אין במפה הזו שכבת ״דפים״.
import json,re,sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import flowmap as fm, tilemap
SRC,OUT=sys.argv[1:3]
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
CHN=json.load(open(os.path.join(D,'chapters.json')))['t']
MISH=json.load(open(os.path.join(D,'mishna.json')))['tractates']; MORD={t['he']:i for i,t in enumerate(MISH)}
def clean(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
SECS=[('זרעים',['Seder Zeraim']),('מועד',['Seder Moed']),('נשים',['Seder Nashim']),('נזיקין · טהרות',['Seder Nezikin','Seder Tahorot'])]   # כל שם על המסכתות שלו: טהרות על נדה (משולם 19.12.2026)
SDHE={'Seder Zeraim':'זרעים','Seder Moed':'מועד','Seder Nashim':'נשים','Seder Nezikin':'נזיקין','Seder Tahorot':'טהרות'}
files=sorted(glob.glob(os.path.join(SRC,'*__Jerusalem Talmud *.json')))
secs=[]
for she,seders in SECS:
  trs=[]
  for f in files:
    if os.path.basename(f).split('__')[0] not in seders: continue
    d=json.load(open(f)); assert d.get('versionTitle')=='Venice Edition',f
    he=d['heTitle'].replace('תלמוד ירושלמי ','').strip(); he={'בכורים':'ביכורים'}.get(he,he); assert he in MORD,he
    en=d['title'].replace('Jerusalem Talmud ','').replace(' ','_')
    W=[]; chs=[]
    for ci,ch in enumerate(d['text']):
      tiles=[]
      for hi,hal in enumerate(ch or []):
        sugs=[]
        for pi,p in enumerate(hal or []):
          ws=clean(p).split()
          if not ws: continue
          ix=list(range(len(W),len(W)+len(ws))); m=(pi==0)
          W+=[[w,None,k==0,'m' if m else None] for k,w in enumerate(ws)]
          if not m and sugs and (len(ws)<40 and not sugs[-1].get('mish')): sugs[-1]['ix']+=ix; continue
          sugs.append({'t':'משנה' if m else ' '.join(ws[:4]).rstrip('.:,')+'…','ix':ix,'mish':m})
        if not sugs: continue
        nm=' '.join(W[sugs[0]['ix'][0]+k][0] for k in range(min(4,len(sugs[0]['ix'])))).rstrip('.:,')
        tiles.append({'label':'הלכה '+fm.heNum(hi+1),'name':nm,'sugs':sugs})
      if not tiles: continue
      names=CHN.get(he) or []
      nm=names[ci][0] if ci<len(names) and names[ci] and names[ci][0] else tiles[0]['name']
      chs.append({'name':nm,'tiles':tiles})
    trs.append((MORD[he],{'en':en,'he':he,'sd':SDHE[os.path.basename(f).split('__')[0]],'W':W,'chs':chs}))
    print(she,'·',he,len(chs),'פרקים',sum(len(c['tiles']) for c in chs),'הלכות',len(W),'מילים',flush=True)
  trs.sort(key=lambda x:x[0]); secs.append({'he':she,'trs':[t for _,t in trs]})
nt=sum(len(s['trs']) for s in secs); npk=sum(len(t['chs']) for s in secs for t in s['trs'])
meta={'kind':'yer','key':'yer','title':'התלמוד הירושלמי','chHead':'','short':'ירושלמי','hit':'ch','card':'label',
  'desc':f"{nt} מסכתות בארבע חטיבות, {npk} פרקים. כל מסכת אריח מלא, ובו הפרקים זה מתחת לזה; בכל פרק אריח לכל הלכה — המשנה ואחריה הסוגיות.",
  'source':'תלמוד ירושלמי — דפוס ונציה רפ״ג (ספריא; הספרייה הלאומית)'}
tilemap.build(secs,OUT,meta,K=int(os.environ.get('K',12)),AR=float(os.environ.get('AR',1.6)))
