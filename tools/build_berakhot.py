# python3 -I tools/build_berakhot.py <Berakhot.json> <tosefta-vilna.json> <tosefta-lieberman.json> <open-tnk/Json> data/mishna.json data/berakhot.json
# בונה את data/berakhot.json: כל מסכת ברכות בבבלי (ויקיטקסט דרך ספריא, CC-BY-SA), לפי פרקים ועמודים,
# ותיוג מקור לכל מילה — חישובי, לא ידני:
#   t = תנ״ך   : המילים שאחרי ציון מקור "(ספר פרק, פסוק)" שנמצאות ברצף בפסוק עצמו (Json/ של התנ״ך שלי)
#   m = משנה   : המשנה שבראש כל סוגיה (מ"מתני׳" עד "גמ׳"), וגם ציטוט של 5+ מילים רצופות מנוסח המשנה
#   s = תוספתא : ברייתא שיש בה 5+ מילים רצופות מן התוספתא (וילנא או ליברמן; התוספתא משמשת להשוואה בלבד, לא מוצגת)
#   b = ברייתא : מסימן ברייתא (תנו רבנן, תניא, תנא…) עד סוף הקטע או עד סימן של דיון (אמר מר, מאי, והא…) — משוער
#   g = גמרא   : כל השאר
import json,re,sys,os
SRC,TV,TL,TNK,MISH,OUT=sys.argv[1:7]
NIK=re.compile('[\u0591-\u05C7]')
FIN=str.maketrans('ךםןףץ','כמנפצ')
def norm(w):
  w=NIK.sub('',w).replace('״','"').replace('׳',"'")
  w=re.sub(r'[^\u05D0-\u05EA"\']','',w)
  m=re.match(r"^([והבלמכש]{0,2})(יהוה|ה'|יי|אדני|יקוק)$",w)
  if m: return re.sub('[וי]','',m.group(1))+'@'
  w=w.replace('"','').replace("'",'')
  w=w.translate(FIN)
  return re.sub('[וי]','',w) or w
def clean(s):
  s=re.sub(r'<[^>]+>',' ',s); return re.sub(r'\s+',' ',s).strip()
# --- התנ״ך
BOOKS={}
for f in os.listdir(TNK):
  if f.endswith('.json') and '-s' not in f:
    d=json.load(open(os.path.join(TNK,f))); BOOKS[d['book_hebrew']]=d['verses']
ALIAS={'ישעיהו':'ישעיה','ירמיהו':'ירמיה','שמואל א':'שמואל א','שמואל ב':'שמואל ב','מלכים א':'מלכים א','מלכים ב':'מלכים ב','דברי הימים א':'דברי הימים א','דברי הימים ב':'דברי הימים ב'}
def hnum(s):
  v={'א':1,'ב':2,'ג':3,'ד':4,'ה':5,'ו':6,'ז':7,'ח':8,'ט':9,'י':10,'כ':20,'ל':30,'מ':40,'נ':50,'ס':60,'ע':70,'פ':80,'צ':90,'ק':100,'ר':200,'ש':300,'ת':400}
  s=re.sub('[^א-ת]','',s); return sum(v.get(c,0) for c in s) or None
def book(name):
  for k in (name,ALIAS.get(name,name)):
    if k in BOOKS: return BOOKS[k]
  for k in BOOKS:
    if k.replace(' ','')==name.replace(' ',''): return BOOKS[k]
  return None
REF=re.compile(r'\((שם|[א-ת]+(?: [א-ת]+){0,2}) ([א-ת"״\']{1,4}),\s*([א-ת"״\']{1,4})(?:\s*-\s*[א-ת"״\',\s]+)?\)')
def verse_words(vs,c,v):
  out=[]
  for k in range(3):
    t=vs.get(f'{c}:{v+k}')
    if t: out+= [norm(x) for x in NIK.sub('',t.replace('\u05BE',' ').replace('׀',' ')).replace('׃','').split()]
  return [x for x in out if x]
# --- התוספתא והמשנה (להשוואה)
def flat(x):
  if isinstance(x,str): return [x]
  r=[]; [r.extend(flat(y)) for y in x]; return r
def grams(texts,n=5):
  from collections import Counter
  G=Counter()
  for t in texts:
    w=[norm(x) for x in clean(t).split()]; w=[x for x in w if x]
    for i in range(len(w)-n+1): G[tuple(w[i:i+n])]+=1
  return {g for g,c in G.items() if c<=2}   # בלי נוסחאות שגורות (״דברי רבי מאיר וחכמים אומרים״)
TG=grams(flat(json.load(open(TV))['text'])+flat(json.load(open(TL))['text']))
MD=json.load(open(MISH)); MG=grams([m for t in MD['tractates'] for ch in t['ch'] for m in ch])
BMARK=('תנו רבנן','ת"ר','תניא','דתניא','והתניא','ותניא','מתיבי','מיתיבי','ורמינהו','תא שמע','ת"ש')
BSTOP=('אמר מר','מאי','והא','אמר רב','אמר רבי','אמר ליה','איבעיא','מתקיף','בשלמא','קשיא','תיובתא','אלמא','שמע מינה','ש"מ')
d=json.load(open(SRC)); assert d['versionTitle']=='Wikisource Talmud Bavli' and d['license']=='CC-BY-SA'
def dname(i): return f"{i//2+1}{'ab'[i%2]}"
chapters=[]; cur=None; inM=False; stats={'t':0,'m':0,'s':0,'b':0,'g':0}; refs_ok=refs_bad=0; lastbook=None
for i,amud in enumerate(d['text']):
  if not amud: continue
  for j,raw in enumerate(amud):
    s=clean(raw)
    if not s: continue
    if cur is None or (s.startswith('מתני') and cur.get('closed')):
      cur={'amudim':[]}; chapters.append(cur)
    # פירוק למילים, עם ציוני מקור
    toks=[]; pos=0; pend=None
    for m in REF.finditer(s):
      for w in s[pos:m.start()].split(): toks.append([w,None])
      bk=m.group(1); bk=lastbook if bk=='שם' else bk; vs=book(bk) if bk else None
      if vs: lastbook=bk; toks.append([None,(vs,hnum(m.group(2)),hnum(m.group(3)))])
      else:
        for w in m.group(0).split(): toks.append([w,None])
      pos=m.end()
    for w in s[pos:].split(): toks.append([w,None])
    words=[]; tags=[]; i2=0
    while i2<len(toks):
      w,ref=toks[i2]
      if ref is None: words.append(w); tags.append(None); i2+=1; continue
      vs,c,v=ref; vw=verse_words(vs,c,v) if c and v else []
      seq=[]; k=i2+1
      while k<len(toks) and toks[k][1] is None: seq.append(toks[k][0]); k+=1
      ns=[norm(x) for x in seq]
      best=0
      for st in range(len(vw)):
        L=0
        while L<len(ns) and st+L<len(vw) and ns[L]==vw[st+L]: L+=1
        best=max(best,L)
      if best: refs_ok+=1
      else: refs_bad+=1
      # "וגו׳" שאחרי הציטוט שייך לו
      if best and best<len(seq) and norm(seq[best]) in ('גו','וגו','וגומר'): best+=1
      for q in range(len(seq)):
        words.append(seq[q]); tags.append('t' if q<best else None)
      i2=k
    # משנה שבראש הסוגיה
    if s.startswith('מתני'): inM=True
    if 'הדרן' in s: cur['closed']=True; cur.setdefault('name',re.sub(r'.*הדרן עלך\s*','',s).replace('וסליקא לה מסכת ברכות','').strip())
    for q,w in enumerate(words):
      if inM and re.match(r'^גמ[\'׳]',w): inM=False
      if inM and tags[q] is None: tags[q]='m'
    # ברייתא לפי סימן
    nw=[w.replace('״','"').replace('׳',"'") for w in words]
    q=0; spans=[]
    while q<len(words):
      two=' '.join(nw[q:q+2]); one=nw[q]
      nxt=nw[q+1] if q+1<len(nw) else ''
      if one in ('תנא','ותנא','דתנא') and nxt not in ('היכא','אקרא','קמא','בתרא','דידן','דמתניתין','קאי','לא') and tags[q] is None: one='תניא'
      if tags[q] is None and (two in BMARK or one in BMARK):
        e=q+(2 if two in BMARK else 1)
        while e<len(words):
          if ' '.join(nw[e:e+2]) in BSTOP or nw[e] in BSTOP: break
          e+=1
        e=min(e,len(words)); spans.append((q,e)); q=max(e,q+1)
      else: q+=1
    # השוואה לתוספתא ולמשנה (5 מילים רצופות)
    nn=[norm(w) for w in words]
    cov_t=[False]*len(words); cov_m=[False]*len(words)
    for a in range(len(words)-4):
      g=tuple(nn[a:a+5])
      if g in TG:
        for z in range(a,a+5): cov_t[z]=True
      if g in MG:
        for z in range(a,a+5): cov_m[z]=True
    def runs_of(cov,minlen):
      r=[];a=0
      while a<len(cov):
        if cov[a]:
          e=a
          while e<len(cov) and cov[e]: e+=1
          if e-a>=minlen: r.append((a,e))
          a=e
        else: a+=1
      return r
    for a,e in spans:
      n=e-a; tos=sum(cov_t[a:e])>=max(7,n*.4); mis=sum(cov_m[a:e])>=max(5,n*.5)
      for z in range(a,e):
        if tags[z] is None: tags[z]='s' if tos else ('m' if mis else 'b')
    for a,e in runs_of(cov_t,7):
      for z in range(a,e):
        if tags[z] is None or tags[z]=='g': tags[z]='s'
    for a,e in runs_of(cov_m,7):
      for z in range(a,e):
        if tags[z] is None: tags[z]='m'
    for z in range(len(words)):
      if tags[z] is None: tags[z]='g'
    # רצפים
    runs=[]
    for tg in tags:
      if runs and runs[-1][0]==tg: runs[-1][1]+=1
      else: runs.append([tg,1])
      stats[tg]+=1
    am=cur['amudim']
    if not am or am[-1]['d']!=dname(i): am.append({'d':dname(i),'segs':[]})
    am[-1]['segs'].append([' '.join(words),''.join(f'{t}{n}' for t,n in runs)])
for c in chapters: c.pop('closed',None)
out={'source':'תלמוד בבלי, מסכת ברכות — ויקיטקסט דרך ספריא (Wikisource Talmud Bavli), CC-BY-SA. ציוני המקור (פרק ופסוק) הוסרו מן הטקסט ומשמשים לתיוג.',
     'tags':{'t':'תנ״ך','m':'משנה','s':'תוספתא','b':'ברייתא','g':'גמרא'},
     'note':'תיוג המקורות חישובי: תנ״ך — לפי ציוני המקור והשוואה לפסוק; משנה — המשנה שבסוגיה וציטוטים של 5+ מילים; תוספתא — ברייתא שיש בה 5+ מילים רצופות מן התוספתא; ברייתא — לפי לשונות הפתיחה (תנו רבנן, תניא…), גבולות משוערים.',
     'chapters':chapters}
json.dump(out,open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print('chapters',len(chapters),[c.get('name') for c in chapters]); print('words by tag',stats); print('refs matched',refs_ok,'unmatched',refs_bad)
