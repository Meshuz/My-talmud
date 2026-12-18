# python3 -I tools/build_tursa.py tur|sa <out dir: data/tur|data/sa>
#   מקורות (env): SA_OC SA_YD SA_EH SA_CM = קבצי השולחן ערוך; SCH_OC SCH_YD SCH_EH SCH_CM = מבנה ספריא (schema) לכל חלק;
#   TUR_OC TUR_YD TUR_EH TUR_CM = קבצי הטור.
# ארבעה טורים ושולחן ערוך — כל ארבעת החלקים (בקשת משולם, 18.12.2026; קודם: אורח חיים בלבד), בפריסה של הבבלי (tools/flowmap.py):
#   חלק (אורח חיים, יורה דעה, אבן העזר, חושן משפט) = חטיבה; ״הלכות״ (מבנה Topic של ספריא לשולחן ערוך) = יחידה (כמו מסכת);
#   בתוך ההלכות — ״פרקים״ בגובה אחיד: קבוצות סימנים רצופים (כ-CHW מילים); סימן = אריח, ושמו הכותרת המודגשת בשולחן ערוך;
#   בשולחן ערוך כל סעיף פסקה; בטור כל פסקה של המהדורה (קצרה מ-40 מילים מצטרפת לקודמת).
#   הגהות הרמ״א (במהדורה בתוך <small>) מסומנות בתג h, והשכבה ״הלכה״ מציגה אותן.
# נוסחים (נחלת הכלל, ספריא; הספרייה הלאומית): טור — דפוס וילנא תרפ״ג; שולחן ערוך — אורח חיים: מגיני ארץ, למברג תרנ״ג;
#   יורה דעה: אשלי רברבי, למברג תרמ״ח; אבן העזר: אפי רברבי, למברג תרמ״ו; חושן משפט: למברג תרנ״ח. לא תורת אמת 363 (CC-BY-NC).
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import flowmap as fm, tilemap
KIND,OUT=sys.argv[1:3]
CHW=int(os.environ.get('CHW',3500))
PARTS=[('OC','אורח חיים','Orach Chayim'),('YD','יורה דעה',"Yoreh De'ah"),('EH','אבן העזר','Even HaEzer'),('CM','חושן משפט','Choshen Mishpat')]
def strip(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
def body(s): return re.sub(r'^<b>.*?</b>(<br>)?','',s)
def sa_words(p):
  """מילים + תג בסיס: h בתוך <small> (הגהות הרמ״א)"""
  s=body(p).replace('<small>',' \x01 ').replace('</small>',' \x02 ')
  out=[]; small=False
  for w in strip(s).split():
    if w=='\x01': small=True; continue
    if w=='\x02': small=False; continue
    out.append((w,'h' if small else None))
  return out
NAMERX=re.compile(r'[.,]?\s*ו?ב[וה] (סעיף אחד|[א-ת"״׳\']+ סעיפ(ים|ות)?|סעיפ(ים|ות)? [א-ת"״׳\']+)\.?:?$')
secs=[]; nsim=0
for code,phe,pen in PARTS:
  sa=json.load(open(os.environ['SA_'+code])); assert sa.get('license')=='Public Domain',code
  st=sa['text']; st=st[''] if isinstance(st,dict) else st
  names=[]
  for s in st:
    m=re.match(r'<b>(.*?)</b>',s[0]) if s else None
    names.append(NAMERX.sub('',strip(m.group(1))).strip().rstrip('.:,') if m else '')
  if KIND=='tur':
    d=json.load(open(os.environ['TUR_'+code])); assert d.get('license')=='Public Domain',code; text=d['text'][pen]['']
  else: text=st
  sch=json.load(open(os.environ['SCH_'+code])); groups=[]
  for n in sch['alts']['Topic']['nodes']:
    r=n['wholeRef'].split()[-1]; r0=r.split('-')[0]
    a=int(r0.split(':')[0])+(1 if ':' in r0 and int(r0.split(':')[1])>1 else 0)   # ״הלכות״ שמתחילות באמצע סימן — מהסימן הבא
    if groups and a<=groups[-1][0]:   # אין להן סימן משלהן: מצטרפות לשם הקודמות (״הלכות כלאי זרעים וכלאי בהמה״)
      groups[-1][2]+=' ו'+n['heTitle'].replace('הלכות ',''); continue
    groups.append([a,0,n['heTitle']]); groups[-1][1]=len(text)
  for i in range(len(groups)-1): groups[i][1]=groups[i+1][0]-1   # סימן שאינו בשום ״הלכות״ — לקודמות
  groups[0][0]=1
  S={'he':phe,'trs':[]}; HL=[]
  for gi,(a,b,gh) in enumerate(groups):
    W=[]; sims=[]
    for si in range(a,min(b,len(text))+1):
      paras=text[si-1]; sugs=[]
      for pi,p in enumerate(paras):
        ws=sa_words(p) if KIND=='sa' else [(w,None) for w in strip(body(p)).split()]
        if not ws: continue
        ix=list(range(len(W),len(W)+len(ws))); W+=[[w,None,k==0,g] for k,(w,g) in enumerate(ws)]
        t=('סעיף '+fm.heNum(pi+1)) if KIND=='sa' else ' '.join(w for w,_ in ws[:4]).rstrip('.:,')+'…'
        sugs.append({'t':t,'ix':ix})
      if not sugs: continue
      if KIND=='tur': sugs=fm.merge_sugs(sugs)
      nm=names[si-1] if si-1<len(names) else ''
      sims.append({'label':'סימן '+fm.heNum(si),'name':nm,'sugs':sugs})
    if not sims: continue
    nsim+=len(sims); HL.append({'he':gh,'W':W,'sims':sims})
  # לבנים כמו מסכתות הבבלי (משולם 14:35–14:36 ״ממש לא מסודר״: ששים הלכות זו מעל זו נתנו רצועות שטוחות):
  # הלכות סמוכות מצטרפות ללבנה אחת (כ-NB לבנים בחלק, לפי מספר המילים); בתוך הלבנה כל הלכות = פרק עם מסגרת ושם,
  # וכל סימן = אזור עם פוליגון ושם. הלכות גדולות עומדות לבדן.
  tot=sum(len(h['W']) for h in HL); NB=min(len(HL),int(os.environ.get('NB',9))); bricks=[]; cur=[]; acc=0; done=0
  for h in HL:
    if cur and len(bricks)<NB-1 and acc+len(h['W'])/2>(tot-done)/(NB-len(bricks)):
      bricks.append(cur); done+=acc; cur=[]; acc=0
    cur.append(h); acc+=len(h['W'])
  if cur: bricks.append(cur)
  short=lambda t:t.replace('הלכות ','',1)
  for bi,br in enumerate(bricks):
    W=[]; chs=[]
    for h in br:
      off=len(W); W+=h['W']
      for t in h['sims']:
        for sg in t['sugs']: sg['ix']=[i+off for i in sg['ix']]
      chs.append({'name':h['he'],'tiles':h['sims']})
    he=br[0]['he'] if len(br)==1 else br[0]['he']+' – '+short(br[-1]['he'])
    S['trs'].append({'en':('Tur_' if KIND=='tur' else 'SA_')+code+'_%02d'%(bi+1),'he':he,'sd':phe,'W':W,'chs':chs})
    print(phe,'·',he,len(br),'הלכות',sum(len(h['sims']) for h in br),'סימנים',len(W),'מילים',flush=True)
  secs.append(S)
title='ארבעה טורים' if KIND=='tur' else 'שולחן ערוך'
src=('ארבעה טורים — דפוס וילנא תרפ״ג (ספריא; הספרייה הלאומית), נחלת הכלל' if KIND=='tur' else
     'שולחן ערוך עם הגהות הרמ״א — או״ח: מגיני ארץ, למברג תרנ״ג; יו״ד: אשלי רברבי, למברג תרמ״ח; אה״ע: אפי רברבי, למברג תרמ״ו; חו״מ: למברג תרנ״ח (ספריא; הספרייה הלאומית), נחלת הכלל')
nh=sum(len(t['chs']) for s in secs for t in s['trs'])
meta={'kind':'rambam','key':KIND,'title':title,'chHead':'','short':'טור' if KIND=='tur' else 'שו״ע','hit':'tile','card':'name',
  'desc':f"ארבעה חלקים, {nh} הלכות, {nsim} סימנים. כל חלק חטיבה; הלכות סמוכות בלבנה אחת, כל הלכות פרק עם מסגרת, כל סימן אזור עם שמו"+(", וכל סעיף פסקה." if KIND=='sa' else ", וכל פסקה במהדורה פסקה."),
  'source':src}
tilemap.build(secs,OUT,meta,K=8,AR=float(os.environ.get('AR',1.6)))
