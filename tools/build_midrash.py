# python3 -I tools/build_midrash.py tos|mhl|rbh|agd|zhr <src dir> data/<key>
# מפות ספרות חז״ל שמחוץ לתלמוד (משולם, 19.12.2026: ״מפות נוספות עבור ספרות המדרש. מדרשי ההלכה השונים, מדרשי האגדה ומדרש רבה״;
#   ״תוסיף גם מפה של התוספתא״; ״ותוסיף גם מפה של ספר הזוהר״) — באותה פריסת לבנים (tools/tilemap.py), כמו משנה תורה:
#   חטיבה = ספר המקרא / סדר / סוג; חיבור (או מסכת, או פרשה בזוהר) = לבנה; בתוכה הפרקים / הפרשות / הפיסקאות זורמים,
#   כל אחד אזור עם פוליגון ושם (מילות הפתיחה), וכל סימן / הלכה / פסקה של המהדורה — פסקה (קצרה מ-40 מילים מצטרפת לקודמת).
# קבצי המקור: ייצוא ספריא (storage.googleapis.com/sefaria-export/json/...), שמורים ב-<src dir> בשם הנתיב עם _ במקום / ורווח.
#   הרישיון של כל קובץ נבדק ונרשם ב-source של המפה. מדרש רבה (תורת אמת) ומכילתא דר״י (מהדורת בארי) — CC-BY-NC:
#   אין להם במאגר נוסח פתוח אחר; מוצגים בייחוס, באתר שאינו מסחרי.
import json,re,sys,os,glob,itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import flowmap as fm, tilemap
KEY,SRC,OUT=sys.argv[1:4]
def clean(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<sup[^>]*>.*?</sup>|<i class="footnote">.*?</i>','',s))).strip()
def flat(x):
  if isinstance(x,str): return [x]
  if isinstance(x,list): return [s for y in x for s in flat(y)]
  if isinstance(x,dict): return [s for y in x.values() for s in flat(y)]
  return []
def load(pat):
  fs=glob.glob(os.path.join(SRC,pat)); assert len(fs)==1,(pat,fs); d=json.load(open(fs[0])); return d
LIC={}
MAXW=int(os.environ.get('MAXW',30000))   # לבנה — עד כ-30 אלף מילים
def lic(d,name):
  LIC.setdefault(d.get('license') or 'unknown',[]).append(name); return d
SN={'Chapter':'פרק','Paragraph':'פיסקא','Parasha':'פרשה','Psalm':'מזמור','Daf':'דף','Verse':'פסוק','Tosefta':'הלכה','Comment':'פסקה'}
ENH={'Chapter':'פרק','Section':'פרשה','Mekhilta':'מכילתא','Petichta':'פתיחתא','Additions':'הוספות','Supplement':'הוספה'}
def entitle(en):
  m=re.match(r'^(Chapter|Section) (\d+)$',en)
  return ENH[m.group(1)]+' '+fm.heNum(int(m.group(2))) if m else None
def nikud(t): return re.sub(r'[\u0591-\u05C7]','',t)
def leaves(text,schema,path=()):
  """עובר על עץ הצמתים (dict + schema של ספריא): (שמות הצמתים בעברית, תוכן)"""
  if not isinstance(text,dict): yield path,text; return
  nodes={n.get('enTitle',''):n for n in (schema or {}).get('nodes',[])}
  for k,v in text.items():
    n=nodes.get(k,{}); he=nikud(n.get('heTitle') or '') or entitle(k) or ('' if k=='' else k)
    yield from leaves(v,n,path+((he,) if he else ()))
def opening(ws,n=4):
  """שם לפי מילות הפתיחה, בלי ציוני מקור וסימני מהדורה: ״[א]״, ״(שמות יב א)״"""
  t=re.sub(r'\[[^\]]{0,12}\]|\([^)]{0,40}\)|[\u0591-\u05C7]','',' '.join(ws[:40]))
  t=re.sub(r'["״“”]',' ',t).split()
  return ' '.join(t[:n]).rstrip('.:,;')+'…' if t else ' '.join(ws[:n])+'…'
class Work:
  def __init__(s,en,he,sd): s.en=en; s.he=he; s.sd=sd; s.W=[]; s.tiles=[]
  def tile(s,label,paras,named=None,minw=40):
    """אזור (פרק / פרשה / פיסקא): label = ״פרק ג׳״, פסקאות = מחרוזות; named(i) = שם לפסקה i (כמו ״סימן ב׳״)"""
    sugs=[]
    for i,p in enumerate(paras):
      ws=clean(p).split()
      if not ws: continue
      ix=list(range(len(s.W),len(s.W)+len(ws))); s.W+=[[w,None,k==0,None] for k,w in enumerate(ws)]
      nm=named(i) if named else None
      sugs.append({'t':(nm+' · ' if nm else '')+opening(ws),'ix':ix,'hard':bool(nm)})
    if not sugs: return
    sugs=fm.merge_sugs(sugs,minw)
    s.tiles.append({'label':label,'name':opening([s.W[q][0] for q in sugs[0]['ix'][:40]]),'sugs':sugs})
  def T(s):
    """רשימת לבנים: חיבור גדול מ-MAXW מילים נחתך ללבנים רצופות (בגבולות האזורים), כדי שלא תהיה לבנה אחת ענקית
    שעמודותיה בגובה כל המפה; שם הלבנה — ״בראשית רבה · פרשה א׳–כ׳״"""
    print(' ',s.sd,'·',s.he,len(s.tiles),'אזורים',len(s.W),'מילים',flush=True)
    n=len(s.W); k=max(1,round(n/MAXW)); out=[]; i=0
    if k==1: return [{'en':s.en,'he':s.he,'sd':s.sd,'W':s.W,'chs':[{'name':'','tiles':s.tiles}]}]
    for j in range(k):
      goal=n*(j+1)/k; grp=[]
      while i<len(s.tiles) and (not grp or j==k-1 or s.tiles[i]['sugs'][-1]['ix'][-1]<=goal or s.tiles[i]['sugs'][0]['ix'][0]<goal-(s.tiles[i]['sugs'][-1]['ix'][-1]-goal)):
        grp.append(s.tiles[i]); i+=1
      if not grp: continue
      a=grp[0]['sugs'][0]['ix'][0]; W=s.W[a:grp[-1]['sugs'][-1]['ix'][-1]+1]
      tl=[{**t,'sugs':[{**g,'ix':[x-a for x in g['ix']]} for g in t['sugs']]} for t in grp]
      l0,l1=[re.sub(r'^מסכתא ד','',grp[q]['label'].split(' · ')[0]) for q in (0,-1)]; w0=l0.split(' ')[0]   # ספרא: רק שם הדבורא / הפרשה
      rng=(l0+'–'+(l1[len(w0)+1:] if l1.startswith(w0+' ') and ' ' in l1 else l1)) if l0 and l1 and l0!=l1 else l0 or fm.heNum(j+1)
      out.append({'en':f'{s.en}_{j+1}','he':getattr(s,'base',s.he)+' · '+rng,'sd':s.sd,'W':W,'chs':[{'name':'','tiles':tl}]})
    return out
def units(content,unit,label0=''):
  """תוכן עלה → אזורים: [ (label, פסקאות) ]. רשימה של מחרוזות = אזור אחד; רשימה של רשימות = אזור לכל איבר"""
  if isinstance(content,str): return [(label0,[content])]
  if content and all(isinstance(x,str) or not x for x in content): return [(label0,[x for x in content if x])]
  out=[]
  for i,x in enumerate(content):
    ps=[p for y in (x if isinstance(x,list) else [x]) for p in ([' '.join(flat(y))] if isinstance(y,list) else [y]) if p]
    if ps: out.append(((label0+' · ' if label0 else '')+unit+' '+fm.heNum(i+1),ps))
  return out
TBOOK={'Bereshit':'בראשית','Shemot':'שמות','Vayikra':'ויקרא','Bamidbar':'במדבר','Devarim':'דברים'}
G=lambda *xs:[t for x in xs for t in x]
def generic(pat,en,sd,unit=None,he=None,leaf_unit=True,skip=(),bybook=False,short=None):
  """bybook: חיבור על התורה לפי הפרשות (תנחומא) — לבנה לכל ספר בתורה, כדי שלא תהיה לבנה אחת ענקית"""
  d=lic(load(pat),en); he=he or d['heTitle']; w=Work(en.replace(' ','_'),he,sd); out=[]
  if short: w.base=short   # שם קצר ללבנים שנחתכו: ״מכילתא דר״י · פסחא–ויהי בשלח״
  sn=d.get('sectionNames') or ['Chapter','Paragraph']; u=unit or SN.get(sn[0],'פרק')
  keys=list(d['text'].keys()) if isinstance(d['text'],dict) else []
  for (path,c),k in zip(leaves(d['text'],d.get('schema')),itertools.chain(keys,itertools.repeat(None))):
    if any(p in skip for p in path): continue
    if bybook and k in TBOOK:
      if w.tiles: out+=w.T()
      w=Work(en.replace(' ','_')+'_'+k,he+' · '+TBOOK[k],sd); w.base=short or he
    lab=' · '.join(path)
    if isinstance(c,list) and c and isinstance(next((x for x in c if x),''),list) and leaf_unit and path and lab:
      # עלה בעל שם (פרשה בתנחומא, דבורא בספרא): אזור אחד, והאיברים — פסקאות (״סימן א׳ · …״)
      ps=[' '.join(flat(x)) for x in c]; idx=[i for i,p in enumerate(ps) if p]
      w.tile(lab,[ps[i] for i in idx],named=lambda j,idx=idx:'סימן '+fm.heNum(idx[j]+1))
    else:
      for l,ps in units(c,u,lab): w.tile(l,ps)
  return out+w.T()
SEDER={'Seder Zeraim':'זרעים','Seder Moed':'מועד','Seder Nashim':'נשים','Seder Nezikin':'נזיקין','Seder Kodashim':'קדשים','Seder Tahorot':'טהרות'}
if KEY=='tos':
  D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
  MISH=json.load(open(os.path.join(D,'mishna.json')))['tractates']; MORD={t['he']:i for i,t in enumerate(MISH)}
  ALIAS={'כלים קמא':('כלים',.1),'כלים מציעא':('כלים',.2),'כלים בתרא':('כלים',.3),'בכורים':('ביכורים',0),'מעשרות':('מעשרות',0),'מכשירין':('מכשירין',0)}
  secs=[]
  for sen,she in SEDER.items():
    trs=[]
    for f in sorted(glob.glob(os.path.join(SRC,'Tosefta_Vilna_Edition_'+sen.replace(' ','_')+'_*.json'))):
      d=json.load(open(f)); lic(d,d['title'])
      he=d['heTitle'].replace('תוספתא ','').replace('תוספתא','').strip()
      base,fr=ALIAS.get(he,(he,0))
      if base not in MORD:
        alt={'מעשר שני':'מעשר שני','עבודה זרה':'עבודה זרה','מועד קטן':'מועד קטן','ראש השנה':'ראש השנה','בבא קמא':'בבא קמא','בבא מציעא':'בבא מציעא','בבא בתרא':'בבא בתרא','תענית':'תענית','מקוואות':'מקואות','ידים':'ידיים','טבול יום':'טבול יום','עוקצין':'עוקצים','עדויות':'עדיות','מכשירין':'מכשירין','כתובות':'כתובות'}
        base=alt.get(base,base)
      o=MORD.get(base,999)+fr
      if o>=999: print('  ? לא במשנה:',he)
      w=Work(d['title'].replace('Tosefta ','').replace(' ','_').replace("'",''),he,she)
      for ci,ch in enumerate(d['text']):
        hs=[x for x in (ch or []) if x]
        if hs: w.tile('פרק '+fm.heNum(ci+1),hs,named=None,minw=1)   # כל הלכה פסקה (הלכות התוספתא קצרות)
      trs+=[(o+q*.01,t) for q,t in enumerate(w.T())]
    trs.sort(key=lambda x:x[0]); secs.append({'he':she,'trs':[t for _,t in trs]})
  meta={'kind':'rambam','key':'tos','title':'התוספתא','short':'תוספתא','hit':'tile','card':'label',
    'desc':f"{len({t['en'].split('_Kamma')[0].split('_Metzia')[0].split('_Batra')[0] if t['en'].startswith('Kelim') else t['en'].rsplit('_',1)[0] if t['en'][-2:-1]=='_' else t['en'] for s in secs for t in s['trs']})} מסכתות בששה סדרים (כלים בשלוש בבות). כל סדר חטיבה, כל מסכת לבנה; הפרקים זורמים בה, כל פרק עם פוליגון ושם, וכל הלכה פסקה.",
    'source':'תוספתא — דפוס וילנא (מכון ממרא, דרך ספריא), נחלת הכלל'}
  K=10
elif KEY=='mhl':
  secs=[{'he':'שמות','trs':G(generic('*Mekhilta_DeRabbi_Yishmael_Hebrew_Beeri*','Mekhilta DeRabbi Yishmael','שמות',unit='פרשה',short='מכילתא דר״י'),
                            generic('*Mekhilta_DeRabbi_Shimon_Ben_Yochai_Hebrew_Mechilta*','Mekhilta DeRabbi Shimon','שמות',unit='פרק',short='מכילתא דרשב״י'))},
        {'he':'ויקרא','trs':G(generic('*Sifra_Hebrew_Venice*','Sifra','ויקרא'))},
        {'he':'במדבר','trs':G(generic('*Sifrei_Bamidbar_Hebrew_Wikisource*','Sifrei Bamidbar','במדבר',unit='פיסקא'),
                             generic('*Sifrei_Zuta_Hebrew_Leipzig*','Sifrei Zuta','במדבר',unit='פרק'))},
        {'he':'דברים','trs':G(generic('*Sifrei_Devarim_Hebrew_Sifrei_Devarim,_Hebrew*','Sifrei Devarim','דברים',unit='פיסקא'),
                             generic('*Midrash_Tannaim_on_Deuteronomy*','Midrash Tannaim','דברים',unit='פרק',short='מדרש תנאים'))}]
  meta={'kind':'rambam','key':'mhl','title':'מדרשי ההלכה','short':'מדרשי הלכה','hit':'tile','card':'label',
    'desc':"מכילתא דרבי ישמעאל ודרבי שמעון בן יוחאי, ספרא, ספרי וספרי זוטא, ספרי דברים ומדרש תנאים — לפי ספרי התורה. כל חיבור לבנה; הפרשות והפיסקאות זורמות בה, כל אחת עם פוליגון ושם.",
    'source':'ספריא: מכילתא דר״י — מהדורת בארי, קורן תשע״ט (CC-BY-NC); מכילתא דרשב״י — הופמן 1905; ספרא — ונציה ש״ה; ספרי במדבר — ויקיטקסט (CC-BY-SA); ספרי זוטא — לייפציג 1917; ספרי דברים; מדרש תנאים — ברלין 1908 (נחלת הכלל)'}
  K=8
elif KEY=='rbh':
  # חטיבות שוות גובה: בראשית רבה לבדו; שאר המדרשים בזוגות (כל שם מעל המדרש שלו, לפי sd)
  R=[[('Bereshit','בראשית רבה')],[('Shemot','שמות רבה'),('Vayikra','ויקרא רבה')],[('Bamidbar','במדבר רבה'),('Devarim','דברים רבה')],
     [('Shir_HaShirim','שיר השירים רבה'),('Ruth','רות רבה')],[('Eikhah','איכה רבה'),('Kohelet','קהלת רבה'),('Esther','אסתר רבה')]]
  secs=[{'he':' · '.join(h for _,h in g),'trs':[t for en,h in g for t in generic(f'*Midrash_Rabbah_{en}_Rabbah_Hebrew_Midrash_Rabbah_--_TE.json',en+' Rabbah',h,unit='פרשה')]} for g in R]
  meta={'kind':'rambam','key':'rbh','title':'מדרש רבה','short':'מדרש רבה','hit':'tile','card':'label',
    'desc':"עשרה מדרשים: חמשה על התורה וחמשה על המגילות. כל מדרש לבנה; הפרשות זורמות בה, כל פרשה עם פוליגון ושם, וכל פסקה של המהדורה פסקה.",
    'source':'מדרש רבה — מהדורת תורת אמת (על פי דפוס וילנא), דרך ספריא; CC-BY-NC'}
  K=8
elif KEY=='agd':
  secs=[{'he':'תנחומא','trs':generic('*Midrash_Tanchuma_Hebrew_Midrash_Tanchuma_--_Torat_Emet*','Midrash Tanchuma','תנחומא',bybook=True,short='תנחומא')},
        {'he':'תנחומא בובר · אגדת בראשית','trs':generic('*Midrash_Tanchuma_Buber_Hebrew*','Tanchuma Buber','תנחומא בובר',bybook=True)+
                               generic('*Aggadat_Bereshit_Hebrew_Krakow*','Aggadat Bereshit','אגדת בראשית')},
        {'he':'פסיקתות','trs':G(generic('*Pesikta_DeRav_Kahana_Hebrew*','Pesikta DeRav Kahana','פסיקתות',unit='פיסקא'),
                              generic('*Pesikta_Rabbati_Hebrew_OYW*','Pesikta Rabbati','פסיקתות',unit='פיסקא',leaf_unit=False))},
        {'he':'על הנביאים והכתובים','trs':G(generic('*Midrash_Shmuel_Hebrew_Krakow*','Midrash Shmuel','על הנביאים והכתובים',unit='פרשה'),
                              generic('*Midrash_Tehillim_Hebrew_OYW*','Midrash Tehillim','על הנביאים והכתובים',unit='מזמור'),
                              generic('*Midrash_Mishlei_Hebrew_*','Midrash Mishlei','על הנביאים והכתובים',unit='פרק'))},
        {'he':'ספרי אגדה','trs':G(generic('*Pirkei_DeRabbi_Eliezer_Hebrew_Pirke_DeRabbi_Eliezer,_Sefaria*','Pirkei DeRabbi Eliezer','ספרי אגדה',unit='פרק'),
                              generic('*Tanna_DeBei_Eliyahu_Rabbah_Hebrew_OYW*','Tanna DeBei Eliyahu Rabbah','ספרי אגדה',unit='פרק'),
                              generic('*Tanna_DeBei_Eliyahu_Zuta_Hebrew*','Tanna DeBei Eliyahu Zuta','ספרי אגדה',unit='פרק',leaf_unit=False),
                              generic('*Seder_Olam_Rabbah_Seder_Olam_Rabbah_Hebrew*','Seder Olam Rabbah','ספרי אגדה',unit='פרק',leaf_unit=False))}]
  meta={'kind':'rambam','key':'agd','title':'מדרשי האגדה','short':'מדרשי אגדה','hit':'tile','card':'label',
    'desc':"תנחומא (הנדפס ובובר) ואגדת בראשית; פסיקתא דרב כהנא ופסיקתא רבתי; מדרש שמואל, תהלים ומשלי; פרקי דרבי אליעזר, תנא דבי אליהו וסדר עולם. כל חיבור לבנה, והפרשות והפרקים זורמים בה.",
    'source':'ספריא: תנחומא — תורת אמת; תנחומא בובר (1885); אגדת בראשית (קרקא 1903); פסיקתא דרב כהנא — מנדלבוים (CC-BY); פסיקתא רבתי, מדרש תהלים, תנא דבי אליהו (OYW); מדרש שמואל (קרקא 1893); מדרש משלי (בובר); פרקי דר״א; סדר עולם (ורשה 1904)'}
  K=8
elif KEY=='zhr':
  d=lic(load('*Zohar_Zohar_Hebrew_Sulam_Edition*'),'Zohar'); nodes=d['schema']['nodes']
  BOOK={'Introduction':'בראשית','Bereshit':'בראשית','Shemot':'שמות','Vayikra':'ויקרא','Bamidbar':'במדבר','Devarim':'דברים','Vaetchanan':'דברים'}
  secs=[]; cur='בראשית'
  for n in nodes:
    en=n['enTitle']; c=d['text'].get(en)
    if not c: continue
    cur=BOOK.get(en,cur)
    if not secs or secs[-1]['he']!=cur: secs.append({'he':cur,'trs':[]})
    w=Work('Zohar_'+en.replace(' ','_'),n['heTitle'],cur)
    # הפרשה = לבנה; בתוכה ״אזורים״ של כ-2500 מילים (רצף הקטעים של המהדורה), כל קטע פסקה
    ps=[' '.join(flat(x)) for x in c]; grp=[]; n_=0
    for p in ps:
      if not p: continue
      grp.append(p); n_+=len(p.split())
      if n_>=2500: w.tile('',grp); grp=[]; n_=0
    if grp: w.tile('',grp)
    if len(w.W)>=200: secs[-1]['trs']+=w.T()   # בלי שאריות זעירות (״תוספות״ של 6 מילים)
  meta={'kind':'rambam','key':'zhr','title':'ספר הזוהר','short':'זוהר','hit':'tile','card':'label',
    'desc':"ספר הזוהר על התורה, לפי הפרשות: כל ספר בתורה חטיבה, כל פרשה (וחיבורים כמו ספרא דצניעותא) לבנה, ובה קטעי המהדורה.",
    'source':'ספר הזוהר — הנוסח הארמי של מהדורת הסולם, ירושלים תש״ה (ספריא; הספרייה הלאומית)'}
  K=8
else: sys.exit('key?')
print('רישיונות:',{k:len(v) for k,v in LIC.items()}, {k:v for k,v in LIC.items() if k not in('Public Domain',)})
tilemap.SECG=int(os.environ.get('SECG',400)); tilemap.UGY=int(os.environ.get('UGY',180))
tilemap.build(secs,OUT,meta,K=K,AR=float(os.environ.get('AR',1.6)))
