# python3 -I tools/build_bavli.py <dir of Wikisource Bavli json> data/mishna.json data/berakhot.json data/bavli
# בונה את מפת התלמוד הבבלי כולו (בקשת משולם, 18.12.2026), מראש, כדי שהדפדפן לא יצטרך לשבור 1.8 מיליון מילים לשורות:
#   data/bavli/layout.json  — הגאומטריה: 4 חטיבות (זרעים+מועד, נשים, נזיקין, קדשים+טהרות), אריח לכל מסכת, ובתוכו
#                             הפריסה של ברכות: פרק = חטיבה פנימית, אריח לכל משנה, סוגיות; כל העמודות ברוחב אחיד (BCW)
#   data/bavli/t/<מסכת>.json — שורות הטקסט של המסכת, בסדר הגאומטריה (נטען רק כשמתקרבים)
# הטקסט: ויקיטקסט דרך ספריא (Wikisource Talmud Bavli, CC-BY-SA). ברכות — מ-data/berakhot.json, עם תיוג המקורות.
# רוחב מילה = סכום רוחב האותיות בגופן המפה (tools/glyphs_frank13.json, נמדד בדפדפן; סטייה ≤ 0.4px למילה).
import json,re,sys,os,bisect
SRC,MISH,BER,OUT=sys.argv[1:5]
G=json.load(open(os.path.join(os.path.dirname(__file__),'glyphs_frank13.json')))['w']
SP=G[' ']
def ww(w): return sum(G.get(c,7.0) for c in w)
LH,MG,CG,BCW=20,5,36,250
SUGGAP=MG*2; BTG=int(os.environ.get('BTG',22)); BTP=10; BG=int(os.environ.get('BG',60)); TTG=int(os.environ.get('TTG',120)); TPAD=70; SECG=int(os.environ.get('SECG',320))
SEDERS=[('Zeraim',['Berakhot']),('Moed',['Shabbat','Eruvin','Pesachim','Yoma','Sukkah','Beitzah','Rosh Hashanah','Taanit','Megillah','Moed Katan','Chagigah']),
 ('Nashim',['Yevamot','Ketubot','Nedarim','Nazir','Sotah','Gittin','Kiddushin']),
 ('Nezikin',['Bava Kamma','Bava Metzia','Bava Batra','Sanhedrin','Makkot','Shevuot','Avodah Zarah','Horayot']),
 ('Kodashim',['Zevachim','Menachot','Chullin','Bekhorot','Arakhin','Temurah','Keritot','Meilah','Tamid']),('Tahorot',['Niddah'])]
SECTIONS=[(['זרעים','מועד'],['Zeraim','Moed']),(['נשים'],['Nashim']),(['נזיקין'],['Nezikin']),(['קדשים','טהרות'],['Kodashim','Tahorot'])]
NIK=re.compile('[\u0591-\u05C7]')
REF=re.compile(r'\((?:שם|[א-ת]+(?: [א-ת]+){0,2}) [א-ת"״\']{1,4},\s*[א-ת"״\']{1,4}(?:\s*-\s*[א-ת"״\',\s]+)?\)')
def clean(s):
  s=re.sub(r'<[^>]+>',' ',s); s=REF.sub(' ',s); return re.sub(r'\s+',' ',s).strip()
def dname(i): return f"{i//2+1}{'ab'[i%2]}"
def nrm(s): return [w for w in re.sub('[וי]','',re.sub(r'[^א-ת ]','',NIK.sub('',s.replace('\u05BE',' ')))).split() if w]
MD=json.load(open(MISH)); MT={t['en']:t for t in MD['tractates']}
# ---------- מילים של כל מסכת: (מילה, עמוד, תחילת קטע, תג) ----------
# שכבת המקורות לכל מסכת (משולם, 18.12.2026): אותו תיוג כמו בברכות — tools/srctag.py; צריך TNK=<open-tnk/Json> TOS=<תיקיית התוספתא>
TAGGER=None
if os.environ.get('TNK') and os.environ.get('TOS'):
  sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import srctag
  TAGGER=srctag.Tagger(os.environ['TNK'],MISH,os.environ['TOS'])
def words_raw(en):
  d=json.load(open(os.path.join(SRC,en.replace(' ','_')+'.json'))); assert d['license']=='CC-BY-SA',en
  out=[]
  if TAGGER: TAGGER.start()
  for i,amud in enumerate(d['text']):
    first=True
    for raw in amud or []:
      if TAGGER:
        ws,tg=TAGGER.seg(srctag.clean(raw))
        for k,w in enumerate(ws): out.append([w,dname(i) if first else None,k==0,tg[k]]); first=False
        continue
      s=clean(raw)
      if not s: continue
      for k,w in enumerate(s.split(' ')): out.append([w,dname(i) if first else None,k==0,None]); first=False
  return out
def words_ber():
  d=json.load(open(BER)); out=[]
  for c in d['chapters']:
    for a in c['amudim']:
      first=True
      for t,r in a['segs']:
        tags=[]; [tags.extend([g]*int(n)) for g,n in re.findall(r'([a-z])(\d+)',r)]
        for k,w in enumerate(t.split(' ')): out.append([w,a['d'] if first else None,k==0,tags[k] if k<len(tags) else 'g']); first=False
  return out
# ---------- פרקים, אריחי משנה, סוגיות ----------
def structure(en):
  W=words_ber() if en=='Berakhot' else words_raw(en)
  chs=[]; cur=None; closed=True
  for i,(w,d,st,tg) in enumerate(W):
    mt=st and w in('מתני׳',"מתני'")
    if cur is None or (mt and closed): cur={'W':[],'name':''}; chs.append(cur); closed=False
    cur['W'].append(i)
    if w=='הדרן' and i+1<len(W) and W[i+1][0]=='עלך':
      closed=True; nm=[]; j=i+2
      while j<len(W) and len(nm)<3 and not re.match(r'^(וסליקא|מתני|גמ[׳\'])',W[j][0]):
        nm.append(W[j][0]); j+=1
        if re.search(r'[.:,]$',nm[-1]): break
      nm=[w for w in nm if w!='פרק']
      cur['name']='' if nm and nm[0]=='מסכת' else re.sub(r'[.:,]$','',' '.join(nm)).strip()
  mt_all=MT.get(en)
  allm=[(ci,mi,nrm(m)[:8]) for ci,ch in enumerate(mt_all['ch']) for mi,m in enumerate(ch)] if mt_all else []
  for ch in chs:
    ix=ch['W']
    # אריחים: מ״מתני׳״ אחד עד הבא
    tiles=[]; t=None
    for i in ix:
      w,d,st,tg=W[i]
      if (st and w in('מתני׳',"מתני'")) or t is None: t={'W':[]}; tiles.append(t)
      t['W'].append(i)
    for t in tiles:
      mw=[]
      for i in t['W']:
        if W[i][2] and re.match(r"^גמ[׳']",W[i][0]): break
        mw.append(W[i][0])
      t['mw']=mw; t['ms']=set(nrm(' '.join(mw))); t['nums']=[]; t['m']=W[t['W'][0]][0] in('מתני׳',"מתני'")
    # סוגיות (כמו בברכות): גבול במתני׳, בגמ׳ ובנקודתיים בסוף יחידה
    for t in tiles:
      u=[]; c=None; tw=t['W']
      for k,i in enumerate(tw):
        w,d,st,tg=W[i]; hard=st and re.match(r"^(מתני|גמ)[׳']",w) is not None
        if c is None or hard or (k>0 and W[tw[k-1]][0].endswith(':')): c={'k':k,'n':0,'hard':hard,'m':hard and w.startswith('מתני')}; u.append(c)
        c['n']+=1
      m=[]
      for x in u:
        if m and m[-1]['n']<=10 and not m[-1]['m'] and not x['hard']: m[-1]['n']+=x['n']
        else: m.append(x)
      m2=[]
      for x in m:
        w=W[tw[x['k']]][0]
        if m2 and not x['hard'] and not m2[-1]['m'] and (w.startswith('ו') or x['n']<40): m2[-1]['n']+=x['n']
        else: m2.append(x)
      t['sugs']=[]
      for x in m2:
        ws=[W[i][0] for i in tw[x['k']:x['k']+x['n']]]
        if x['m']: title='המשנה'
        else:
          a=1 if re.match(r"^גמ[׳']",ws[0]) else 0
          while a<len(ws) and re.match(r'^[\[(]',ws[a]):
            while a<len(ws) and not re.search(r'[\])]',ws[a]): a+=1
            a+=1
          q=ws[a:a+12]; kk=next((j for j,w in enumerate(q) if w.endswith(':')),-1)
          if 0<=kk<8: title=re.sub(r"\s*(וכו'?|כו')$",'',' '.join(q[:kk+1]).rstrip(':.'))
          else: title=' '.join(q[:5]).rstrip('.:,')+'…'
        t['sugs'].append({'t':title,'ix':tw[x['k']:x['k']+x['n']]})
    ch['tiles']=tiles
  # מספרי המשניות בכל אריח: כל משנה לאריח שמשנתו חופפת הכי הרבה ממילות פתיחתה (בכל המסכת, בסדר עולה)
  T=[t for ch in chs for t in ch['tiles']]; lo=0
  for ci,mi,f in allm:
    bt=-1; bs=0
    for j,t in enumerate(T):
      if j<lo or not t['m']: continue
      sc=sum(1 for w in f if w in t['ms'])
      if sc>bs: bs=sc; bt=j
    if bt>=0 and bs>=min(4,len(f)): T[bt]['nums'].append((ci,mi)); lo=bt
  return W,chs
# ---------- שבירת שורות ברוחב קבוע ----------
def wrap(W,ix,cw):
  lines=[]; cur=[]; w0=0
  for i in ix:
    x=ww(W[i][0])
    if cur and w0+SP+x>cw: lines.append((cur,w0)); cur=[]; w0=0
    w0+=(SP if cur else 0)+x; cur.append(i)
  if cur: lines.append((cur,w0))
  return lines
def place(ls,cap,cb=None):
  """מניח סוגיות (ls: רשימת השורות של כל סוגיה) בעמודות בגובה cap; מחזיר מספר עמודות"""
  n=1; y=0
  for si,s in enumerate(ls):
    L=len(s)
    for li in range(L):
      pre=SUGGAP if (li==0 and y>0) else 0
      need=pre+(LH*2 if li==0 and L>1 else LH)
      if y>0 and y+need>cap: n+=1; y=0; pre=0; cb and cb('col',None)
      y+=pre; cb and cb((si,li),y); y+=LH
  return n
def ncols(ns,cap):
  """כמו place, בלי לעבור שורה שורה (ns: מספר השורות של כל סוגיה)"""
  n=1; y=0; cm=int(cap//LH)
  for L in ns:
    if y>0:
      if y+SUGGAP+(LH*2 if L>1 else LH)>cap: n+=1; y=0
      else: y+=SUGGAP
    c=int((cap-y)//LH)
    if L<=c: y+=L*LH; continue
    r=L-c; k=-(-r//cm); n+=k; y=(r-(k-1)*cm)*LH
  return n
# רוחב העמודה של כל פרק נבחר מתוך CWS, כדי שהפרק ימלא את גובה המסכת בלי שארית גדולה (צמצום רווחים, משולם 18.12.2026)
CWS=list(range(int(os.environ.get('CW0',220)),int(os.environ.get('CW1',290))+1,10)); PEN=float(os.environ.get('PEN',0.25))
def tile_h(t,nc,cw):
  key=(nc,cw); m=t.setdefault('hm',{})
  if key in m: return m[key]
  ns=t['ln'][cw]; tot=sum(n*LH+SUGGAP for n in ns)
  lo=max(LH*2,tot/nc-SUGGAP); hi=tot+LH*3
  for _ in range(22):
    mm=(lo+hi)/2
    if ncols(ns,mm)<=nc: hi=mm
    else: lo=mm
  m[key]=int(hi+.999); return m[key]
NMAX=48
def prep(en):
  W,chs=structure(en)
  for ch in chs:
    for t in ch['tiles']:
      t['ln']={}
      for cw in CWS: t['ln'][cw]=[len(wrap(W,s['ix'],cw)) for s in t['sugs']]
    memo={}
    def chH(nc,cw,ch=ch,memo=memo):
      if (nc,cw) not in memo: memo[(nc,cw)]=sum(BTP+tile_h(t,nc,cw) for t in ch['tiles'])+(len(ch['tiles'])-1)*BTG
      return memo[(nc,cw)]
    ch['H']=chH
  return {'en':en,'W':W,'chs':chs}
def chfit(ch,Ht):
  """הצירוף (עמודות, רוחב עמודה) הצר ביותר שבו הפרק נכנס בגובה Ht; עם קנס קטן על סטייה מ-BCW"""
  best=None
  for cw in CWS:
    if ch['H'](NMAX,cw)>Ht: continue
    lo,hi=1,NMAX
    while lo<hi:
      m=(lo+hi)//2
      if ch['H'](m,cw)<=Ht: hi=m
      else: lo=m+1
    w=lo*(cw+CG)-CG; sc=w+PEN*lo*abs(cw-BCW)
    if best is None or sc<best[0]: best=(sc,w,lo,cw)
  return best
def tr_width(T,Ht):
  fs=[chfit(ch,Ht) for ch in T['chs']]
  if None in fs: return None,None
  return sum(f[1] for f in fs)+(len(fs)-1)*BG,fs
def tr_height(T,Wsec):
  """הגובה הקטן ביותר שבו כל פרקי המסכת נכנסים ברוחב Wsec"""
  lo=max(min(ch['H'](NMAX,cw) for cw in CWS) for ch in T['chs']); hi=max(ch['H'](1,CWS[-1]) for ch in T['chs'])
  w,_=tr_width(T,hi)
  if w>Wsec: return None
  for _ in range(30):
    m=(lo+hi)/2; w,_=tr_width(T,m)
    if w is not None and w<=Wsec: hi=m
    else: lo=m
  return int(hi+.999)
# ---------- הכל ----------
HE={t['en']:t['he'] for t in MD['tractates']}
secs=[]
for heads,sds in SECTIONS:
  S=[]
  for sd,ts in SEDERS:
    if sd in sds:
      for en in ts: W_,chs_=structure(en); T={'en':en,'W':W_,'chs':chs_}; T['sd']=sd; S.append(T); print(en,len(T['chs']),'chapters',sum(len(t['sugs']) for ch in T['chs'] for t in ch['tiles']),'sugyot',flush=True)
  secs.append({'he':' · '.join(heads),'trs':S})
# ---------- הפריסה (משולם, 18.12.2026, מחליף את ״כל הפרקים באותו גובה״): tools/tilemap.py ----------
# חטיבה = סדר (שוות גובה); מסכת = אריח מלא ברוחב קבוע, גובהו לפי גודלה; בתוכה הפרקים זה מתחת לזה;
# בכל פרק אריח לכל משנה (מ״מתני׳״ עד הבא) — זה לצד זה, ומספר העמודות של כל אריח לפי אורך המשנה והגמרא שאחריה.
def heNum(n):
  o=['','א','ב','ג','ד','ה','ו','ז','ח','ט'];t=['','י','כ','ל','מ','נ','ס','ע','פ','צ']
  if n==15: return 'ט״ו'
  if n==16: return 'ט״ז'
  s=t[n//10]+o[n%10]; return (s[:-1]+'״'+s[-1]) if len(s)>1 else s+'׳'
for S in secs:
  for T in S['trs']:
    W=T['W']; T['he']=HE[T['en']]; chs=[]
    for ci,ch in enumerate(T['chs']):
      name=ch['name'] or ' '.join(w for w in [W[i][0] for i in ch['W'][:4]] if not w.startswith('מתני'))[:30].rsplit(' ',1)[0]
      tiles=[]
      for t in ch['tiles']:
        nums=t['nums']
        if nums:
          same=all(a==ci for a,_ in nums); lab=('משנה ' if same else 'פרק '+heNum(nums[0][0]+1)+' משנה ')+heNum(nums[0][1]+1)+('–'+heNum(nums[-1][1]+1) if len(nums)>1 and nums[-1][0]==nums[0][0] and nums[-1][1]!=nums[0][1] else '')
        else: lab='משנה' if t['m'] else ''
        nm=re.sub(r'\([^)]*\)','',' '.join(t['mw'][1 if t['m'] else 0:])).replace('(','').replace(')','').split()
        tiles.append({'label':lab,'name':re.sub(r'[.,:]$','',' '.join(nm[:4])),'sugs':t['sugs']})
      chs.append({'name':name,'tiles':tiles})
    T['chs']=chs
    if not TAGGER and T['en']!='Berakhot':
      for w in W: w[3]=None
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import tilemap
meta={'source':'תלמוד בבלי — ויקיטקסט דרך ספריא (Wikisource Talmud Bavli), CC-BY-SA'}
tilemap.build(secs,OUT,meta,K=int(os.environ.get('K',16)),AR=float(os.environ.get('AR',1.6)))
if TAGGER: print('tags',TAGGER.stats,'refs',TAGGER.refs)
