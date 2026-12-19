# python3 -I tools/build_links.py <dir of Sefaria links*.csv> <dir of Wikisource Bavli json> data
# שכבות הקישורים של הבבלי (משולם, 19.12.2026): ״מסורת הש״ס״ (בין סוגיות בש״ס), ״תורה אור״ (מן התלמוד לתנ״ך)
# ו״עין משפט״ (מן התלמוד לרמב״ם, לטור ולשולחן ערוך) — קווים על המפה.
# המקור: טבלת הקישורים של ספריא (storage.googleapis.com/sefaria-export/links/links*.csv):
#   מסורת הש״ס = סוג ״mesorat hashas״ בין שתי מסכתות בבלי;
#   תורה אור   = קישורי ספריא בין הבבלי לפסוק בתנ״ך (סוג ריק או ״quotation״ — הפניות הפסוקים שבגמרא);
#   עין משפט   = סוג ״ein mishpat / ner mitsvah״ / ״ein mishpat״ אל משנה תורה, טור ושולחן ערוך (סמ״ג — לא על המפה).
# מיקום כל קטע ספריא (״שבת לא ע״א:5״) בשורות המפה: תחילת העמוד ידועה (am בקובץ המסכת), ובתוך העמוד — לפי חלקו
# היחסי של הקטע במילים בנוסח ויקיטקסט (מקורב, בדיוק של שורה או שתיים). ברמב״ם, בטור ובשו״ע — לפי פרק/הלכה וסימן/סעיף
# שבפריסה (תוויות ״פרק ג׳״, ״הלכה ו׳״, ״סימן רמ״ב״, ״סעיף א׳״).
#   data/links/shas.json  {"n":…, "L":[ti,li,amud, tj,lj,amud, …]}
#   data/links/torah.json {"books":[…], "L":[ti,li,amud, book,chapter,verse, …]}
#   data/links/ein.json   {"maps":["rambam","tur","sa"], "trs":[[…],[…],[…]], "L":[ti,li,amud, map,tr,li2,a,b, …]}
import csv,glob,json,os,re,sys,bisect,collections
LINKS,WSB,DATA=sys.argv[1:4]
csv.field_size_limit(10**8)
BL=json.load(open(os.path.join(DATA,'bavli/layout.json')))
TRS=[t['en'] for t in BL['trs']]; TI={en:i for i,en in enumerate(TRS)}
NIK=re.compile('[\u0591-\u05C7]')
REF=re.compile(r'\((?:שם|[א-ת]+(?: [א-ת]+){0,2}) [א-ת"״\']{1,4},\s*[א-ת"״\']{1,4}(?:\s*-\s*[א-ת"״\',\s]+)?\)')
def clean(s):
  s=re.sub(r'<[^>]+>',' ',s); s=REF.sub(' ',s); return re.sub(r'\s+',' ',s).strip()
def amud_idx(d):  # '31a' → 60
  m=re.match(r'^(\d+)([ab])$',d); return (int(m.group(1))-1)*2+(m.group(2)=='b') if m else None

# ---------- הבבלי: (מסכת, עמוד, קטע) → שורה ----------
class Tract:
  def __init__(s,en):
    d=json.load(open(os.path.join(DATA,'bavli/t',en.replace(' ','_')+'.json')))
    s.nl=len(d['lines']); st=[0]
    for l in d['lines']: st.append(st[-1]+(len(l.split(' ')) if l else 0))
    s.st=st; s.amst={}
    for li,wi,a in d['am']: s.amst[amud_idx(a)]=st[li]+wi
    ks=sorted(s.amst); s.amend={k:(s.amst[ks[i+1]] if i+1<len(ks) else st[-1]) for i,k in enumerate(ks)}
    src=json.load(open(os.path.join(WSB,en.replace(' ','_')+'.json')))['text']
    s.seg={}
    for i,am in enumerate(src):
      if i not in s.amst: continue
      c=[len(clean(x).split()) if clean(x) else 0 for x in (am or [])]; tot=sum(c) or 1; cum=[0]
      for x in c: cum.append(cum[-1]+x)
      s.seg[i]=[x/tot for x in cum]
  def line(s,a,sg):  # sg: מספר קטע מ-1, או None = אמצע העמוד
    if a not in s.amst: return None
    w0,w1=s.amst[a],s.amend[a]
    if sg is None: f=.5
    else:
      fr=s.seg.get(a); 
      if not fr: f=0
      else: f=fr[min(max(sg-1,0),len(fr)-1)]
    w=w0+int((w1-w0)*f+.5)
    return max(0,min(s.nl-1,bisect.bisect_right(s.st,w)-1))
TR={}
def tract(en):
  if en not in TR: TR[en]=Tract(en)
  return TR[en]
BREF=re.compile(r'^(.+?) (\d+[ab])(?::(\d+))?(?:-.*)?$')
def bpos(ref):
  m=BREF.match(ref)
  if not m or m.group(1) not in TI: return None
  en=m.group(1); a=amud_idx(m.group(2)); li=tract(en).line(a,int(m.group(3)) if m.group(3) else None)
  return None if li is None else (TI[en],li,a)

# ---------- מספרים עבריים בתוויות הפריסה ----------
GV={c:v for c,v in zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])}
def gem(s): return sum(GV.get(c,0) for c in s)
def num_of(label,word):
  m=re.search(word+r' ([א-ת״׳"\']+)',label); return gem(m.group(1)) if m else None

# ---------- הרמב״ם, הטור, השו״ע: אינדקס (יחידה, א, ב) → (קובץ, שורה) ----------
def tm_index(key,tw,sw):
  L=json.load(open(os.path.join(DATA,key,'layout.json'))); idx={}; names=[]
  for ti,t in enumerate(L['trs']):
    names.append(t['en']); li=0
    for c in t['chs']:
      for tl in c['tiles']:
        a=num_of(tl['label'],tw)
        for si,sg in enumerate(tl['sugs']):
          b=num_of(sg['t'],sw) if sw else si+1
          if a is not None:
            idx.setdefault((t['en'],a,0),(ti,li))
            if b is not None: idx.setdefault((t['en'],a,b),(ti,li))
          for g in sg['segs']: li+=g[2]
  return names,idx,L
RN,RIX,_=tm_index('rambam','פרק','הלכה')
TN,TIX,TL=tm_index('tur','סימן',None)
SN,SIX,SL=tm_index('sa','סימן','סעיף')
PART={'Orach Chayim':'OC','Orach Chaim':'OC',"Yoreh De'ah":'YD','Yoreh Deah':'YD','Even HaEzer':'EH','Choshen Mishpat':'CM'}
def by_part(names,idx,pre):  # בטור ובשו״ע הסימן שייך לאחד מקובצי החלק
  out={}
  for (en,a,b),v in idx.items():
    m=re.match(pre+r'_([A-Z]{2})_',en)
    if m: out.setdefault((m.group(1),a,b),v)
  return out
TPX=by_part(TN,TIX,'Tur'); SPX=by_part(SN,SIX,'SA')
HREF=re.compile(r'^(Mishneh Torah|Tur|Shulchan Arukh), (.+?) (\d+)(?::(\d+))?(?:[:\-].*)?$')
def hpos(ref):
  m=HREF.match(ref)
  if not m: return None
  bk,part,a,b=m.group(1),m.group(2),int(m.group(3)),int(m.group(4)) if m.group(4) else 0
  if bk=='Mishneh Torah':
    en=part.replace(',','').replace(' ','_'); v=RIX.get((en,a,b)) or RIX.get((en,a,0)); return (0,)+v+(a,b) if v else None
  p=PART.get(part)
  if not p: return None
  X=TPX if bk=='Tur' else SPX; v=X.get((p,a,b)) or X.get((p,a,0))
  return ((1 if bk=='Tur' else 2),)+v+(a,b) if v else None

# ---------- התנ״ך ----------
TBOOKS=['Genesis','Exodus','Leviticus','Numbers','Deuteronomy','Joshua','Judges','I Samuel','II Samuel','I Kings','II Kings','Isaiah','Jeremiah','Ezekiel','Hosea','Joel','Amos','Obadiah','Jonah','Micah','Nahum','Habakkuk','Zephaniah','Haggai','Zechariah','Malachi','Psalms','Proverbs','Job','Song of Songs','Ruth','Lamentations','Ecclesiastes','Esther','Daniel','Ezra','Nehemiah','I Chronicles','II Chronicles']
TBI={b:i for i,b in enumerate(TBOOKS)}
TREF=re.compile(r'^(.+?) (\d+)(?::(\d+))?(?:-.*)?$')
def tpos(ref):
  m=TREF.match(ref)
  if not m or m.group(1) not in TBI: return None
  return (TBI[m.group(1)],int(m.group(2)),int(m.group(3) or 0))

# ---------- מעבר על הקישורים ----------
shas=set(); torah=set(); ein=set(); miss=collections.Counter()
for f in sorted(glob.glob(os.path.join(LINKS,'links*.csv'))):
  if 'by_book' in f: continue
  for r in csv.reader(open(f,encoding='utf-8')):
    if len(r)<7: continue
    a,b,t,ta,tb,ca,cb=r[:7]
    ia,ib=ta in TI,tb in TI
    if not(ia or ib): continue
    if ia and ib:
      if t!='mesorat hashas': continue
      p,q=bpos(a),bpos(b)
      if not p or not q: miss['shas']+=1; continue
      if (p[0],p[1])==(q[0],q[1]): continue
      shas.add(min(p,q)+max(p,q)); continue
    tal,oth,oc=(a,b,cb) if ia else (b,a,ca)
    if oc=='Tanakh' and t in('','quotation'):
      q=tpos(oth)
      if not q: continue
      p=bpos(tal)
      if not p: miss['torah']+=1; continue
      torah.add(p+q)
    elif oc=='Halakhah' and t.startswith('ein mishpat'):
      if not oth.startswith(('Mishneh Torah,','Tur,','Shulchan Arukh,')): continue
      q=hpos(oth); p=bpos(tal)
      if not q or not p: miss['ein:'+oth.split(',')[0]]+=1; continue
      ein.add(p+q)
os.makedirs(os.path.join(DATA,'links'),exist_ok=True)
def dump(name,obj):
  json.dump(obj,open(os.path.join(DATA,'links',name+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
flat=lambda S:[x for r in sorted(S) for x in r]
SRC='קישורי ספריא (Sefaria links export), מחושב למיקום בשורות המפה — מקורב'
dump('shas',{'src':SRC,'trs':TRS,'n':len(shas),'L':flat(shas)})
dump('torah',{'src':SRC,'trs':TRS,'books':TBOOKS,'n':len(torah),'L':flat(torah)})
dump('ein',{'src':SRC,'trs':TRS,'maps':['rambam','tur','sa'],'mtrs':[RN,TN,SN],'n':len(ein),'L':flat(ein)})
print('shas',len(shas),'torah',len(torah),'ein',len(ein),'miss',dict(miss))
