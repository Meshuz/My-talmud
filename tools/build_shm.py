# python3 -I tools/build_shm.py <Sefer HaMitzvot json (Warsaw 1883)> data/shm
# ספר המצוות לרמב״ם (בקשת משולם, 18.12.2026: ״לא בתוך מפת היד החזקה, אלא לצד, בנפרד״) — מפה משלו, בפריסה של הבבלי (tools/flowmap.py):
#   שלוש חטיבות — הקדמה והשורשים · מצוות עשה · מצוות לא תעשה. בהקדמה: כל שורש ״פרק״ בגובה אחיד;
#   במצוות: ״מצוה א׳ · בהאמנת האלהות״ (תחילת ההגדרה); מצווה = פסקה עם פוליגון ושם (לא אריח — משולם, 18.12.2026: ״חלוקה פנימית לאריחים שלא מובנת לי״); ״פרק״ = מאה מצוות לפי המספור.
# נוסח: Sefer HaMitzvot, Warsaw 1883 (ספריא; הספרייה הלאומית), נחלת הכלל.
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import flowmap as fm, tilemap
SRC,OUT=sys.argv[1:3]
def clean(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
def shm_section(path):
  d=json.load(open(path)); assert d.get('license')=='Public Domain' and 'Warsaw 1883' in d['versionTitle']; t=d['text']; CHW=int(os.environ.get('CHW',10**9))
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
  chs=[{'name':'','tiles':[{'label':'','name':c['name'],'sugs':c['tiles'][0]['sugs']} for c in chs]}]   # הקדמה והשורשים — זרימה אחת, כל שורש אזור עם שם (13:20: ״כמו התלמוד״)
  trs.append({'en':'ShM_Intro','he':'הקדמה והשורשים','sd':'ספר המצוות','W':W,'chs':chs})
  for key,he,en,tail in [('Positive Commandments','מצוות עשה','ShM_Positive','Conclusion for Positive Commandments'),('Negative Commandments','מצוות לא תעשה','ShM_Negative',None)]:
    W=[]; ms=[]
    for i,m in enumerate(t[key]):
      sg=words(m,W)
      if not sg: continue
      first=clean(m[0]); nm=re.sub(r'^ש','',re.sub(r'^(הצווי\s+(אשר\s+)?)','',re.sub(r'^(היא|הוא)\s+','',first)))
      nm=re.split(r'[,.:]',nm)[0].split()
      # בתווית — בלי פועל הפתיחה (״צונו / הזהירנו״), עד ״והוא/וזהו״, עד 4 מילים: ״מצוה א׳ · בהאמנת האלהות״
      if nm and re.match(r'^(צונו|צוונו|הזהירנו|שהזהירנו|הזהיר|צוה)$',nm[0]): nm=nm[1:]
      for k,x in enumerate(nm):
        if x in ('והוא','והיא','וזהו','וזה','והם'): nm=nm[:k]; break
      nm=' '.join(nm[:4])
      # מצווה = פסקה אחת עם פוליגון ושם (״מצוה א׳ · בהאמנת האלהות״), לא אריח
      ms.append({'i':i+1,'sug':{'t':'מצוה '+fm.heNum(i+1)+' · '+nm,'ix':[j for x in sg for j in x['ix']],'hard':True}})
    # ״פרק״ = מאה מצוות (א׳–ק׳, ק״א–ר׳…): חלוקה לפי המספור בלבד, כדי שהמפה תזרום בשורות
    chs=[]
    for h in range(0,len(ms),100):
      g=ms[h:h+100]
      chs.append({'name':'מצוות '+fm.heNum(g[0]['i'])+'–'+fm.heNum(g[-1]['i']),'tiles':[{'label':'','name':'','sugs':[x['sug'] for x in g]}]})
    if tail:
      sg=words(t[tail],W); sg=fm.merge_sugs(sg); sg[0]['t']='חתימה למצוות עשה'; chs[-1]['tiles'][0]['sugs']+=sg
    trs.append({'en':en,'he':he,'sd':'ספר המצוות','W':W,'chs':chs})
    print('ספר המצוות ·',he,len(ms),'מצוות',len(chs),'פרקים',len(W),'מילים',flush=True)
  return [{'he':T['he'],'trs':[T]} for T in trs]
secs=shm_section(SRC)
meta={'kind':'rambam','key':'shm','title':'ספר המצוות לרמב״ם','chHead':'','short':'ספר המצוות','hit':'sug','card':'label',
  'desc':"הקדמה וארבעה עשר שורשים, 248 מצוות עשה ו־365 מצוות לא תעשה. כל מצווה פסקה עם מספרה ותחילת הגדרתה.",
  'source':'ספר המצוות לרמב״ם — דפוס ורשה תרמ״ג (ספריא; הספרייה הלאומית), נחלת הכלל'}
tilemap.build(secs,OUT,meta,K=8,AR=float(os.environ.get('AR',1.6)))
