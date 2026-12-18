# python3 -I tools/build_shm.py <Sefer HaMitzvot json (Warsaw 1883)> data/shm
# ספר המצוות לרמב״ם (בקשת משולם, 18.12.2026: ״לא בתוך מפת היד החזקה, אלא לצד, בנפרד״) — מפה משלו, בפריסה של הבבלי (tools/flowmap.py):
#   שלוש חטיבות — הקדמה והשורשים · מצוות עשה · מצוות לא תעשה. בהקדמה: כל שורש ״פרק״ בגובה אחיד;
#   במצוות: מצווה = אריח (״מצוה א׳״ + תחילת ההגדרה: ״צונו בהאמנת האלהות״), וקבוצות של כ-1500 מילים = ״פרקים״.
# נוסח: Sefer HaMitzvot, Warsaw 1883 (ספריא; הספרייה הלאומית), נחלת הכלל.
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import flowmap as fm
SRC,OUT=sys.argv[1:3]
def clean(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
def shm_section(path):
  d=json.load(open(path)); assert d.get('license')=='Public Domain' and 'Warsaw 1883' in d['versionTitle']; t=d['text']; CHW=int(os.environ.get('CHW',1500))
  def words(ps,W,tag=None):
    sugs=[]
    for p in ps:
      ws=clean(p).split()
      if not ws: continue
      ix=list(range(len(W),len(W)+len(ws))); W+=[[w,None,k==0,None] for k,w in enumerate(ws)]
      sugs.append({'t':' '.join(ws[:4]).rstrip('.:,')+'…','ix':ix})
    return sugs
  trs=[]
  # הקדמה והשורשים: כל שורש ״פרק״, והשם שלו — המשפט הפותח
  W=[]; chs=[]
  intro=[p for v in t['Introductions'].values() for p in v]
  chs.append({'name':'הקדמה','tiles':[{'label':'','name':'','sugs':fm.merge_sugs(words(intro,W))}]})
  for i,sh in enumerate(t['Shorashim']):
    sg=words(sh,W); sg[0]['t']=clean(sh[0]).rstrip(':. ')[:60]; sg[0]['hard']=True
    chs.append({'name':'שורש '+fm.heNum(i+1),'tiles':[{'label':'','name':'','sugs':fm.merge_sugs(sg)}]})
  chs.append({'name':'פתיחה למניין','tiles':[{'label':'','name':'','sugs':words(t['Introduction to the counting of the Mitzvot'],W)}]})
  trs.append({'en':'ShM_Intro','he':'הקדמה והשורשים','sd':'ספר המצוות','W':W,'chs':chs})
  for key,he,en,tail in [('Positive Commandments','מצוות עשה','ShM_Positive','Conclusion for Positive Commandments'),('Negative Commandments','מצוות לא תעשה','ShM_Negative',None)]:
    W=[]; ms=[]
    for i,m in enumerate(t[key]):
      sg=words(m,W)
      if not sg: continue
      first=clean(m[0]); nm=re.sub(r'^ש','',re.sub(r'^(הצווי\s+(אשר\s+)?)','',re.sub(r'^(היא|הוא)\s+','',first)))
      nm=' '.join(re.split(r'[,.:]',nm)[0].split()[:6])
      ms.append({'i':i+1,'n':sum(len(x['ix']) for x in sg),'tile':{'label':'מצוה '+fm.heNum(i+1),'name':nm,'sugs':sg}})
    tot=sum(x['n'] for x in ms); k=max(1,round(tot/CHW)); groups=[]; cur=[]; acc=0; done=0
    for x in ms:
      cur.append(x); acc+=x['n']
      if len(groups)<k-1 and acc>=(tot-done)/(k-len(groups)): groups.append(cur); done+=acc; cur=[]; acc=0
    if cur: groups.append(cur)
    chs=[{'name':'מצוות '+fm.heNum(g[0]['i'])+'–'+fm.heNum(g[-1]['i']),'tiles':[x['tile'] for x in g]} for g in groups]
    if tail:
      sg=words(t[tail],W); chs[-1]['tiles'].append({'label':'','name':'חתימה למצוות עשה','sugs':fm.merge_sugs(sg)})
    trs.append({'en':en,'he':he,'sd':'ספר המצוות','W':W,'chs':chs})
    print('ספר המצוות ·',he,len(ms),'מצוות',len(chs),'קבוצות',len(W),'מילים',flush=True)
  return [{'he':T['he'],'trs':[T]} for T in trs]
secs=shm_section(SRC)
meta={'kind':'rambam','key':'shm','title':'ספר המצוות לרמב״ם','chHead':'','short':'ספר המצוות','hit':'tile','card':'name',
  'desc':"הקדמה וארבעה עשר שורשים, 248 מצוות עשה ו־365 מצוות לא תעשה. כל מצווה אריח עם תחילת הגדרתה.",
  'source':'ספר המצוות לרמב״ם — דפוס ורשה תרמ״ג (ספריא; הספרייה הלאומית), נחלת הכלל'}
fm.build(secs,OUT,meta,range(int(os.environ.get('HA',800)),int(os.environ.get('HB',3400))+1,100),float(os.environ.get('AR',1.6)))
