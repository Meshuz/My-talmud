# python3 -I tools/tag_halacha.py <open-tnk/Json> <SA source json (Maginei Eretz)>
# שכבת המקורות ברמב״ם, בטור ובשולחן ערוך (בקשת משולם, 18.12.2026). חישובית ומשוערת, כמו שכבת המקורות בבבלי:
#   t תנ״ך     : רצף של 4+ מילים מפסוק, או 2+ מילים מפסוק מיד אחרי ״שנאמר / דכתיב / שכתוב…״
#   m משנה     : 6+ מילים רצופות מנוסח המשנה (data/mishna.json)
#   l תלמוד    : 6+ מילים רצופות מן הבבלי (data/bavli/t)
#   r רמב״ם    : בטור ובשו״ע — 6+ מילים רצופות ממשנה תורה (ספר אהבה וזמנים, data/rambam)
#   u טור      : בשו״ע — 6+ מילים רצופות מן הטור (data/tur)
#   h הגה      : בשו״ע — הגהות הרמ״א (במהדורה: בתוך <small>), כשאינן ציטוט
#   g          : לשון החיבור עצמו
# הפלט: tg (רצפי תגים לכל שורה) בקבצי השורות data/<rambam|tur|sa>/t/*.json — אותו פורמט כמו בבבלי.
import json,re,sys,os,glob
from collections import Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import srctag
from srctag import norm, NIK
TNK,SA_SRC=sys.argv[1:3]
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
def nw(text): return [x for x in (norm(w) for w in text.split()) if x]
def grams(seqs,n,maxc):
  C=Counter()
  for w in seqs:
    for i in range(len(w)-n+1): C[hash(tuple(w[i:i+n]))]+=1
  return {g for g,c in C.items() if c<=maxc}
def lines_of(k,en): return json.load(open(os.path.join(D,k,'t',en+'.json')))
# --- המקורות
verses=[]
for f in os.listdir(TNK):
  if f.endswith('.json') and '-s' not in f:
    for v in json.load(open(os.path.join(TNK,f)))['verses'].values():
      verses.append(nw(NIK.sub('',v.replace('\u05BE',' ').replace('׀',' ')).replace('׃','')))
T4=grams(verses,4,3)
BI={}
for vi,v in enumerate(verses):
  for i in range(len(v)-1): BI.setdefault((v[i],v[i+1]),[]).append((vi,i))
MD=json.load(open(os.path.join(D,'mishna.json')))
M5=grams([nw(m) for t in MD['tractates'] for ch in t['ch'] for m in ch],5,2)
bav=[]
for f in glob.glob(os.path.join(D,'bavli','t','*.json')): bav.append(nw(' '.join(json.load(open(f))['lines'])))
L5=grams(bav,5,3); del bav
print('sources ready',flush=True)
MARK={norm(x) for x in ['שנאמר',"שנא'",'דכתיב','כתיב','שכתוב','ככתוב','ונאמר','שנאמרו','הכתוב','דכתיב:']}
def runs_cov(nn,G,n,minlen):
  cov=[False]*len(nn)
  for a in range(len(nn)-n+1):
    if hash(tuple(nn[a:a+n])) in G:
      for z in range(a,a+n): cov[z]=True
  out=[]; a=0
  while a<len(cov):
    if cov[a]:
      e=a
      while e<len(cov) and cov[e]: e+=1
      if e-a>=minlen: out.append((a,e))
      a=e
    else: a+=1
  return out
def tag(words,base,extra):
  """words: מילים לפי הסדר; base: תג בסיס לכל מילה; extra: [(תג, קבוצת גרמים, n)] לפי סדר עדיפות"""
  nn=[norm(w) for w in words]; tg=list(base)
  done=[False]*len(words)
  def put(a,e,t):
    for z in range(a,e):
      if not done[z]: tg[z]=t; done[z]=True
  # תנ״ך: אחרי סימן ציטוט — הרצף הארוך ביותר שנמצא ברצף בפסוק אחד
  for q in range(len(nn)-2):
    if nn[q] in MARK:
      a=q+1; best=0
      for vi,i in BI.get((nn[a],nn[a+1]) if a+1<len(nn) else None,[])[:400]:
        v=verses[vi]; L=0
        while a+L<len(nn) and i+L<len(v) and nn[a+L]==v[i+L]: L+=1
        best=max(best,L)
      if best>=2: put(a,a+best,'t')
  for a,e in runs_cov(nn,T4,4,4): put(a,e,'t')
  for t,G,n in extra:
    for a,e in runs_cov(nn,G,n,6): put(a,e,t)
  return tg
def write(k,en,tg_words):
  d=lines_of(k,en); out=[]; z=0
  for l in d['lines']:
    n=len(l.split(' ')); r=[]
    for g in tg_words[z:z+n]:
      if r and r[-1][0]==g: r[-1][1]+=1
      else: r.append([g,1])
    out.append(''.join(f'{a}{b}' for a,b in r)); z+=n
  assert z==len(tg_words),(k,z,len(tg_words))
  d['tg']=out; json.dump(d,open(os.path.join(D,k,'t',en+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
  st=Counter(tg_words); print(k,{x:round(st[x]/len(tg_words),3) for x in sorted(st)},flush=True)
# --- רמב״ם
rw=' '.join(lines_of('rambam','Rambam')['lines']).split(' ')
write('rambam','Rambam',tag(rw,['g']*len(rw),[('m',M5,5),('l',L5,5)]))
R5=grams([nw(' '.join(lines_of('rambam','Rambam')['lines']))],5,3)
# --- טור
tw=' '.join(lines_of('tur','Tur_OC')['lines']).split(' ')
write('tur','Tur_OC',tag(tw,['g']*len(tw),[('m',M5,5),('l',L5,5),('r',R5,5)]))
U5=grams([nw(' '.join(lines_of('tur','Tur_OC')['lines']))],5,3)
# --- שולחן ערוך: הגהות הרמ״א מתוך המהדורה (<small>), באותו ניקוי כמו tools/build_oc.py
sa=json.load(open(SA_SRC)); base=[]; words=[]
def clean(s):
  s=re.sub(r'<b>.*?</b>(<br>)?','',s) if s.startswith('<b>') else s
  s=s.replace('<small>',' \x01 ').replace('</small>',' \x02 ')
  return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
for sim in sa['text']:
  for p in sim:
    small=False
    for w in clean(p).split():
      if w=='\x01': small=True; continue
      if w=='\x02': small=False; continue
      words.append(w); base.append('h' if small else 'g')
sw=' '.join(lines_of('sa','SA_OC')['lines']).split(' ')
assert sw==words,'SA words differ from the map lines'
write('sa','SA_OC',tag(sw,base,[('m',M5,5),('l',L5,5),('r',R5,5),('u',U5,5)]))
