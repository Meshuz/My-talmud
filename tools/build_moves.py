# python3 -I tools/build_moves.py data
# שכבת ״מהלך הסוגיה״ בכל הבבלי (משולם, 19.12.2026 — כמו השכבה של מפות הסוגיות הבודדות, שם כל שלב סומן ביד).
# כאן חישובי: לפי מונחי המשא ומתן שבגמרא. כל מונח מסומן (אות גדולה), והמשכו נצבע בגוון בהיר עד המונח הבא,
# עד סוף היחידה בדפוס (נקודתיים) או עד מספר מילים מרבי לכל סוג. מקורב: אותו ביטוי משמש לפעמים בהוראה אחרת.
# הפלט: ״mh״ בכל קובץ data/bavli/t/<מסכת>.json — לכל שורה רצפים בפורמט של tg (אותיות: ראו K).
import json,os,re,sys,glob
DATA=sys.argv[1]
W=lambda *a:[re.compile('^'+x+'$') for x in a]
# סוג: (אורך מרבי של ההמשך, [תבניות — רצף מילים, כל מילה ביטוי רגולרי])
K={
 'q':(20,[W('מאי','טעמא'),W('מ"ט'),W('מנא','הני','מילי'),W('מנה"מ'),W('מנלן'),W('מנא','לן'),W('היכי','דמי'),W('ה"ד'),W('מאי','שנא'),W('מ"ש'),
          W('מאי','בינייהו'),W('איבעיא','להו'),W('איבעיא'),W('בעי','מיניה'),W('תיקו')]),
 'k':(35,[W('מיתיבי'),W('איתיביה'),W('ורמינהו'),W('ורמי'),W('והתניא'),W('והתנן'),W('והא','תניא'),W('והא','תנן'),W('והאמר'),W('והא','אמר'),
          W('איני'),W('ותסברא'),W('אי','הכי'),W('א"ה'),W('קשיא'),W('מתקיף','לה'),W('ולטעמיך'),W('מותיב'),W('הניחא')]),
 'r':(30,[W('לא','קשיא'),W('ל"ק'),W('הכא','במאי','עסקינן'),W('הב"ע'),W('אמר','לך'),W('תרגמה'),W('שאני','התם'),W('אלא','אימא'),W('לעולם')]),
 'x':(12,[W('תיובתא'),W('ותיובתא')]),
 'p':(30,[W('תא','שמע'),W('ת"ש'),W('שמע','מינה'),W('ש"מ'),W('מסייע','ליה'),W('לימא','מסייע'),W('תנינא'),W('תניא','נמי','הכי')]),
 'h':(14,[W('הלכתא'),W('והלכתא'),W('והילכתא'),W('הלכה','כ.+'),W('אין','הלכה'),W('ולית','הלכתא'),W('וכן','הלכה'),W('הלכה','למשה')]),
 's':(60,[W('ההוא','(גברא|מרבנן|סבא|תלמידא|ינוקא|יומא|מינא|בר|דאתא|רועה|עובדא)'),W('ההיא','(איתתא|אתתא)'),W('עובדא'),W('הוה','עובדא'),W('איקלע'),W('זימנא','חדא'),
          W('ו?מעשה','ב.+'),W('פעם','אחת')]),
}
PAT=sorted(((g,p) for g,(_,ps) in K.items() for p in ps),key=lambda gp:-len(gp[1]))
def strip(w): return w.rstrip(':.,')
for f in sorted(glob.glob(os.path.join(DATA,'bavli/t/*.json'))):
  d=json.load(open(f)); words=[]; lw=[]
  for l in d['lines']:
    ws=l.split(' ') if l else []; lw.append(len(ws)); words.extend(ws)
  sw=[strip(w) for w in words]; tag=['n']*len(words); i=0; cnt={g:0 for g in K}
  heads=[]
  while i<len(sw):
    hit=None
    for g,p in PAT:
      if i+len(p)<=len(sw) and all(p[q].match(sw[i+q]) for q in range(len(p))):
        if g=='k' and sw[i]=='קשיא' and i and sw[i-1] in ('לא','ולא'): continue
        hit=(g,len(p)); break
    if hit: heads.append((i,)+hit); i+=hit[1]
    else: i+=1
  for hi,(i,g,n) in enumerate(heads):
    cnt[g]+=1
    for q in range(i,i+n): tag[q]=g.upper()
    end=min(heads[hi+1][0] if hi+1<len(heads) else len(words), i+n+K[g][0])
    q=i+n-1
    if not words[q].endswith(':'):
      q+=1
      while q<end:
        tag[q]=g
        if words[q].endswith(':'): break
        q+=1
  mh=[]; p=0
  for n in lw:
    s=''; prev=None; c=0
    for g in tag[p:p+n]:
      if g==prev: c+=1
      else:
        if prev: s+=prev+str(c)
        prev=g; c=1
    if prev: s+=prev+str(c)
    mh.append(s); p+=n
  d['mh']=mh
  json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
  print(os.path.basename(f), cnt)
