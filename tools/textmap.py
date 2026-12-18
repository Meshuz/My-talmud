# פריסת מפת טקסט: ספר → חטיבות (שוות גובה, זו לצד זו) → אריחים (זה מתחת לזה, ברוחב החטיבה) → פסקאות בעמודות.
# אותם עקרונות כמו במסכת בבלי (tools/build_bavli.py): כל פסקה מתחילה בשורה חדשה, רוחב העמודה נבחר לכל חטיבה
# מתוך CWS כדי שהחטיבה תמלא את הגובה, ושארית גדולה נשארת בסוף החטיבה ולא בין האריחים.
import json,os,math
G=json.load(open(os.path.join(os.path.dirname(__file__),'glyphs_frank13.json')))['w']
SP=G[' ']
def ww(w): return sum(G.get(c,7.0) for c in w)
LH,MG,CG,BCW=20,5,36,250
SUGGAP=MG*2; BTG=22; BTP=10; BG=60; NMAX=48
CWS=list(range(220,291,10)); PEN=0.25
def wrap(words,cw):
  lines=[]; cur=[]; w0=0
  for w in words:
    x=ww(w)
    if cur and w0+SP+x>cw: lines.append((cur,w0)); cur=[]; w0=0
    w0+=(SP if cur else 0)+x; cur.append(w)
  if cur: lines.append((cur,w0))
  return lines
def place(ls,cap,cb=None):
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
  n=1; y=0; cm=int(cap//LH)
  for L in ns:
    if y>0:
      if y+SUGGAP+(LH*2 if L>1 else LH)>cap: n+=1; y=0
      else: y+=SUGGAP
    c=int((cap-y)//LH)
    if L<=c: y+=L*LH; continue
    r=L-c; k=-(-r//cm); n+=k; y=(r-(k-1)*cm)*LH
  return n
def tile_h(t,nc,cw):
  m=t.setdefault('hm',{})
  if (nc,cw) in m: return m[(nc,cw)]
  ns=t['ln'][cw]; tot=sum(n*LH+SUGGAP for n in ns)
  lo=max(LH*2,tot/nc-SUGGAP); hi=tot+LH*3
  for _ in range(22):
    mm=(lo+hi)/2
    if ncols(ns,mm)<=nc: hi=mm
    else: lo=mm
  m[(nc,cw)]=int(hi+.999); return m[(nc,cw)]
def prep(secs):
  """secs: [{he, tiles:[{label,name,paras:[{t, words}]}]}]"""
  for s in secs:
    for t in s['tiles']: t['ln']={cw:[len(wrap(p['words'],cw)) for p in t['paras']] for cw in CWS}
    memo={}
    def H(nc,cw,s=s,memo=memo):
      if (nc,cw) not in memo: memo[(nc,cw)]=sum(BTP+tile_h(t,nc,cw) for t in s['tiles'])+(len(s['tiles'])-1)*BTG
      return memo[(nc,cw)]
    s['H']=H
def fit(s,Ht):
  best=None
  for cw in CWS:
    if s['H'](NMAX,cw)>Ht: continue
    lo,hi=1,NMAX
    while lo<hi:
      m=(lo+hi)//2
      if s['H'](m,cw)<=Ht: hi=m
      else: lo=m+1
    w=lo*(cw+CG)-CG; sc=w+PEN*lo*abs(cw-BCW)
    if best is None or sc<best[0]: best=(sc,w,lo,cw)
  return best
def width(secs,Ht):
  fs=[fit(s,Ht) for s in secs]
  if None in fs: return None,None
  return sum(f[1] for f in fs)+(len(fs)-1)*BG,fs
def choose_height(secs,ar=1.6):
  """הגובה שבו השטח הכולל קטן ביותר, ביחס רוחב/גובה קרוב ל-ar"""
  lo=max(min(s['H'](NMAX,cw) for cw in CWS) for s in secs); hi=max(s['H'](1,CWS[-1]) for s in secs)
  best=None; Ht=lo
  while Ht<=hi:
    w,_=width(secs,Ht)
    if w:
      r=w/Ht; sc=w*Ht*(1+2*abs(math.log(r/ar)))
      if best is None or sc<best[0]: best=(sc,Ht)
    Ht=int(Ht*1.01)+1
  return best[1]
def build(secs,Ht):
  """מחזיר (גאומטריה בפורמט של layout.json של הבבלי — מסכת אחת, שורות)"""
  W,fs=width(secs,Ht); xr=W; out=[]; lines=[]
  for s,f in zip(secs,fs):
    nc,cw=f[2],f[3]; P=cw+CG; tw=nc*P-CG
    c={'name':s['he'],'head':s.get('head',''),'x0':round(xr-tw),'x1':round(xr),'nc':nc,'cw':cw,'tiles':[]}
    nt=len(s['tiles']); exH=Ht-s['H'](nc,cw); gy=BTG+(min(exH/(nt-1),LH*3) if nt>1 else 0); ty=0
    for t in s['tiles']:
      ls=[wrap(p['words'],cw) for p in t['paras']]
      cap=tile_h(t,nc,cw)+(exH if nt==1 else 0)
      tl={'label':t['label'],'name':t['name'],'y0':round(ty),'y1':round(ty+BTP+cap),'sugs':[{'t':p['t'],'segs':[]} for p in t['paras']]}
      yb=ty+BTP; col=[0]
      def cb(k,yy):
        if k=='col': col[0]+=1; return
        si,li=k; x1=round(xr-col[0]*P); Y=round(yb+yy); sg=tl['sugs'][si]['segs']
        if sg and sg[-1][0]==x1 and sg[-1][1]+sg[-1][2]*LH==Y: sg[-1][2]+=1
        else: sg.append([x1,Y,1])
        ws,wid=ls[si][li]; lines.append(' '.join(ws))
        if li==len(ls[si])-1: tl['sugs'][si]['lw']=round(wid)
      place(ls,cap,cb)
      c['tiles'].append(tl); ty+=BTP+cap+gy
    out.append(c); xr-=tw+BG
  return W,out,lines
def heNum(n):
  o=['','א','ב','ג','ד','ה','ו','ז','ח','ט'];t=['','י','כ','ל','מ','נ','ס','ע','פ','צ'];h=['','ק','ר','ש','ת','תק','תר','תש','תת','תתק']
  s=h[n//100]+t[(n%100)//10]+o[n%10]
  s=s.replace('יה','טו').replace('יו','טז')
  return (s[:-1]+'״'+s[-1]) if len(s)>1 else s+'׳'
