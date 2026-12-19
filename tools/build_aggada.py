# python3 -I tools/build_aggada.py <Ein Yaakov merged.json> data
# שכבת ״הלכה ואגדה״ בכל הבבלי (משולם, 19.12.2026: ״שכבה שמבחינה בין קטע הלכתי לאגדתא … לכל הש״ס״).
# אין בדפוס סימון של אגדה, ולכן העדות היא ״עין יעקב״ (ר׳ יעקב בן חביב, תקופת שלוניקי, 1516) — לקט כל האגדות שבבבלי.
# הנוסח: ספריא, storage.googleapis.com/sefaria-export/json/Midrash/Aggadah/Ein Yaakov/Hebrew/merged.json (גרסת דעת) —
# להשוואה בלבד, לא מוצג. כל רצף של 4+ מילים (בלי ניקוד, בלי ו׳ וי׳) שמופיע בעין יעקב של אותה מסכת מסמן את מילות הבבלי;
# מילוי פערים קטנים, והשמטת רצפים קצרים (ביטויים שגורים). חישובי ומקורב: עין יעקב מביא לפעמים גם משנה או הלכה שהאגדה צריכה לה.
# הפלט: ״ha״ בכל קובץ data/bavli/t/<מסכת>.json — לכל שורה רצפים בפורמט של tg: a = אגדה, h = הלכה (כל השאר).
import json,os,re,sys,glob
EY,DATA=sys.argv[1:3]
NAMES={'Eiruvin':'Eruvin','Pesakhim':'Pesachim','Khagigah':'Chagigah','Ketubbot':'Ketubot','Zevakhim':'Zevachim','Menakhot':'Menachot','Khullin':'Chullin'}
FIN=str.maketrans('ךםןףץ','כמנפצ')
def norm(w):
  w=re.sub('[\u0591-\u05C7]','',w); w=re.sub('[^א-ת]','',w).translate(FIN)
  return re.sub('[וי]','',w) or None
REF=re.compile(r'\([^()]{1,30}\)')
def ey_tokens(chs):
  out=[]
  def walk(x):
    if isinstance(x,list):
      for y in x: walk(y)
    elif isinstance(x,str):
      s=re.sub(r'<[^>]+>',' ',x); s=REF.sub(' ',s)
      out.extend(t for t in (norm(w) for w in s.split()) if t)
  walk(chs); return out
N=4; GAP=12; MINRUN=12
ey=json.load(open(EY))['text']
tot=[0,0]
for en,chs in ey.items():
  en=NAMES.get(en,en); f=os.path.join(DATA,'bavli/t',en.replace(' ','_')+'.json')
  if not os.path.exists(f): continue
  toks=ey_tokens(chs); sh=set(tuple(toks[i:i+N]) for i in range(len(toks)-N+1))
  d=json.load(open(f)); words=[]; lw=[]
  for l in d['lines']:
    ws=l.split(' ') if l else []; lw.append(len(ws)); words.extend(ws)
  nw=[norm(w) for w in words]; idx=[i for i,t in enumerate(nw) if t]; cov=[0]*len(words)
  for j in range(len(idx)-N+1):
    if tuple(nw[idx[j+q]] for q in range(N)) in sh:
      for q in range(N): cov[idx[j+q]]=1
  # מילוי פערים קטנים בין קטעים מסומנים
  last=None
  for i,c in enumerate(cov):
    if c:
      if last is not None and 0<i-last-1<=GAP:
        for q in range(last+1,i): cov[q]=1
      last=i
  # השמטת רצפים קצרים
  i=0
  while i<len(cov):
    if cov[i]:
      j=i
      while j<len(cov) and cov[j]: j+=1
      if j-i<MINRUN:
        for q in range(i,j): cov[q]=0
      i=j
    else: i+=1
  ha=[]; p=0
  for n in lw:
    s=''; prev=None; cnt=0
    for c in cov[p:p+n]:
      g='a' if c else 'h'
      if g==prev: cnt+=1
      else:
        if prev: s+=prev+str(cnt)
        prev=g; cnt=1
    if prev: s+=prev+str(cnt)
    ha.append(s); p+=n
  d['ha']=ha
  json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
  a=sum(cov); tot[0]+=a; tot[1]+=len(cov)
  print(f'{en:15} {a:7} / {len(cov):7}  {100*a/max(1,len(cov)):5.1f}%   EY {len(toks)}')
print('total',tot, f'{100*tot[0]/tot[1]:.1f}%')
