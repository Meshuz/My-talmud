# פריסת ״זרימה״ כללית — אותה לוגיקה כמו הבבלי (tools/build_bavli.py; משולם, 18.12.2026):
#   חטיבות (זו לצד זו) → בכל חטיבה ״פרקים״ באותו גובה H0, זורמים בשורות, יחידה (מסכת/הלכות) אחר יחידה,
#   ויחידה ארוכה ממשיכה בשורה הבאה (parts); כל החטיבות באותו מספר שורות, וכל שורה מיושרת לרוחב החטיבה.
#   בכל פרק: אריחים זה מתחת לזה, ובהם פסקאות (״סוגיות״) בעמודות; רוחב העמודה נבחר לכל פרק בטווח CWS.
# משמש את הירושלמי, את משנה תורה לרמב״ם כולו, ואת ארבעת חלקי הטור והשולחן ערוך (משולם, 18.12.2026).
# קלט: secs=[{he, trs:[{en, he, sd, W:[[מילה, עמוד|None, תחילת קטע, תג|None]], chs:[{name, head?, tiles:[{label, name, sugs:[{t, ix:[...]}]}]}]}]}]
import json,os,math
G=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'glyphs_frank13.json')))['w']
SP=G[' ']
def ww(w): return sum(G.get(c,7.0) for c in w)
LH,MG,CG,BCW=20,5,36,250
SUGGAP=MG*2; BTG=22; BTP=10; BG=60; TG=320; RG=300; SECG=320
CWS=list(range(220,291,10)); PEN=0.25; NMAX=48
def wrap(W,ix,cw):
  lines=[]; cur=[]; w0=0
  for i in ix:
    x=ww(W[i][0])
    if cur and w0+SP+x>cw: lines.append((cur,w0)); cur=[]; w0=0
    w0+=(SP if cur else 0)+x; cur.append(i)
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
  key=(nc,cw); m=t.setdefault('hm',{})
  if key in m: return m[key]
  ns=t['ln'][cw]; tot=sum(n*LH+SUGGAP for n in ns)
  lo=max(LH*2,tot/nc-SUGGAP); hi=tot+LH*3
  for _ in range(22):
    mm=(lo+hi)/2
    if ncols(ns,mm)<=nc: hi=mm
    else: lo=mm
  m[key]=int(hi+.999); return m[key]
def prep_tr(T):
  W=T['W']
  for ch in T['chs']:
    for t in ch['tiles']: t['ln']={cw:[len(wrap(W,s['ix'],cw)) for s in t['sugs']] for cw in CWS}
    memo={}
    def chH(nc,cw,ch=ch,memo=memo):
      if (nc,cw) not in memo: memo[(nc,cw)]=sum(BTP+tile_h(t,nc,cw) for t in ch['tiles'])+(len(ch['tiles'])-1)*BTG
      return memo[(nc,cw)]
    ch['H']=chH
def chfit(ch,Ht):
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
def rows_of(items,n,RF=1.015,SPLIT=4e6):
  m=len(items)
  if n>m: return None
  pre=[0]
  for w,_ in items: pre.append(pre[-1]+w)
  tb=[0]*(m+1)
  for j in range(1,m): tb[j]=1 if items[j][1]!=items[j-1][1] else 0
  ctb=[0]
  for j in range(1,m+1): ctb.append(ctb[-1]+(tb[j] if j<m else 0))
  def rw(i,j):
    ntb=ctb[j-1]-ctb[i] if j-1>i else 0
    return pre[j]-pre[i]+(j-i-1-ntb)*BG+ntb*TG
  INF=float('inf')
  D=[[INF]*(m+1) for _ in range(n+1)]; D[0][0]=0
  for k in range(1,n+1):
    Dk=D[k]; Dp=D[k-1]
    for j in range(k,m+1):
      best=INF
      for i in range(k-1,j):
        a=Dp[i]
        if a>=best: continue
        v=rw(i,j)
        if v>=best: continue
        best=max(a,v)
      Dk[j]=best
  R=D[n][m]*RF
  E=[[INF]*(m+1) for _ in range(n+1)]; P=[[0]*(m+1) for _ in range(n+1)]; E[0][0]=0
  for k in range(1,n+1):
    for j in range(k,m+1):
      pen=SPLIT if (j<m and not tb[j]) else 0
      for i in range(j-1,k-2,-1):
        w=rw(i,j)
        if w>R: break
        v=E[k-1][i]+(R-w)**2+pen
        if v<E[k][j]: E[k][j]=v; P[k][j]=i
  br=[]; j=m
  for k in range(n,0,-1): i=P[k][j]; br.append((i,j)); j=i
  return R,br[::-1],rw
def build(secs,OUT,meta,H0s,AR=1.6,log=print,TOL=1.25):
  """בונה layout.json (גרסה 2, כמו הבבלי) + t/<en>.json לכל יחידה. מחזיר את ה-layout."""
  for S in secs:
    for T in S['trs']: prep_tr(T)
  best=None
  for H0 in H0s:
    IT=[]
    for S in secs:
      it=[]
      for T in S['trs']:
        fs=[chfit(ch,H0) for ch in T['chs']]
        if None in fs: it=None; break
        it+=[(f[1],T['en']) for f in fs]
      if it is None: IT=None; break
      IT.append(it)
    if IT is None: continue
    tot=sum(w for it in IT for w,_ in it)
    n0=max(1,round(math.sqrt(tot/(AR*H0))))
    for n in range(max(1,n0-2),n0+3) if TOL<5 else range(1,4):
      rs=[rows_of(it,n) for it in IT]
      if None in rs: continue
      Wt=sum(r[0] for r in rs)+(len(rs)-1)*SECG; Ht=n*H0+(n-1)*RG; ar=Wt/Ht
      if ar>AR*TOL or ar<AR/TOL: continue
      sc=Wt*Ht
      if best is None or sc<best[0]: best=(sc,H0,n,rs,IT); log('  H0',H0,'rows',n,'W',round(Wt),'H',Ht,round(ar,2),round(sc/1e9,3))
  _,H0,NR,RS,IT=best; log('  chosen H0',H0,'rows',NR)
  os.makedirs(os.path.join(OUT,'t'),exist_ok=True)
  Wtot=round(sum(r[0] for r in RS)+(len(RS)-1)*SECG); Hc=NR*H0+(NR-1)*RG
  L=dict(meta); L.update({'v':2,'W':Wtot,'H':Hc,'LH':LH,'CG':CG,'BCW':BCW,'H0':H0,'secs':[],'trs':[]})
  xs=Wtot; nlines=0
  for S,(Rsec,brs,rw),it in zip(secs,RS,IT):
    L['secs'].append({'he':S['he'],'x0':round(xs-Rsec),'x1':round(xs)})
    pos=[]
    for r,(i,j) in enumerate(brs):
      slack=Rsec-rw(i,j); add=slack/(j-i-1) if j-i>1 else 0; x=xs
      for q in range(i,j):
        if q>i: x-=(TG if it[q][1]!=it[q-1][1] else BG)+add
        pos.append((r,x)); x-=it[q][0]
    ci_=0
    for T in S['trs']:
      W=T['W']; fs=[chfit(ch,H0) for ch in T['chs']]; nch=len(T['chs'])
      mypos=pos[ci_:ci_+nch]; ci_+=nch; parts=[]
      for (r,x),f in zip(mypos,fs):
        y0=r*(H0+RG)
        if parts and parts[-1]['r']==r: parts[-1]['x0']=round(x-f[1])
        else: parts.append({'r':r,'x0':round(x-f[1]),'x1':round(x),'y0':y0,'y1':y0+H0})
      tr={'en':T['en'],'he':T['he'],'sd':T.get('sd',''),'x0':min(p['x0'] for p in parts),'x1':max(p['x1'] for p in parts),'y0':parts[0]['y0'],'y1':parts[-1]['y1'],'chs':[],
          'parts':[[p['x0'],p['x1'],p['y0'],p['y1']] for p in parts]}
      lines=[]; tags=[]; am=[]; hastg=any(w[3] for w in W)
      for ci,(ch,f) in enumerate(zip(T['chs'],fs)):
        nc,cw=f[2],f[3]; P_=cw+CG; tw=nc*P_-CG; cx=mypos[ci][1]; y=mypos[ci][0]*(H0+RG)
        for t in ch['tiles']:
          for s_ in t['sugs']: s_['lines']=wrap(W,s_['ix'],cw)
        c={'name':ch['name'],'x0':round(cx-tw),'x1':round(cx),'y0':y,'y1':y+H0,'nc':nc,'cw':cw,'tiles':[]}
        if ch.get('head'): c['head']=ch['head']
        nt=len(ch['tiles']); exH=H0-ch['H'](nc,cw); gy=BTG+(min(exH/(nt-1),LH*3) if nt>1 else 0); ty=y
        for t in ch['tiles']:
          cap=tile_h(t,nc,cw)+(exH if nt==1 else 0)
          tl={'label':t['label'],'name':t['name'],'y0':round(ty),'y1':round(ty+BTP+cap),'sugs':[]}
          yb=ty+BTP; col=[0]; sg=[{'t':s['t'],'segs':[]} for s in t['sugs']]
          def cb(k,yy):
            if k=='col': col[0]+=1; return
            si,li=k; s=t['sugs'][si]; x1=round(cx-col[0]*P_); Y=round(yb+yy); sgs=sg[si]['segs']
            if sgs and sgs[-1][0]==x1 and sgs[-1][1]+sgs[-1][2]*LH==Y: sgs[-1][2]+=1
            else: sgs.append([x1,Y,1])
            ix,wid=s['lines'][li]; li_=len(lines); lines.append(' '.join(W[i][0] for i in ix))
            if hastg:
              r=[]
              for i in ix:
                g_=W[i][3] or 'g'
                if r and r[-1][0]==g_: r[-1][1]+=1
                else: r.append([g_,1])
              tags.append(''.join(f'{a}{b}' for a,b in r))
            for q,i in enumerate(ix):
              if W[i][1]: am.append([li_,q,W[i][1]])
            if li==len(s['lines'])-1: sg[si]['lw']=round(wid)
          place([s_['lines'] for s_ in t['sugs']],cap,cb)
          tl['sugs']=sg; c['tiles'].append(tl); ty+=BTP+cap+gy
        tr['chs'].append(c)
      tr['nl']=len(lines); nlines+=len(lines)
      out={'en':T['en'],'lines':lines,'am':am}
      if tags: out['tg']=tags
      json.dump(out,open(os.path.join(OUT,'t',T['en'].replace(' ','_')+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
      L['trs'].append(tr)
    xs-=Rsec+SECG
  json.dump(L,open(os.path.join(OUT,'layout.json'),'w'),ensure_ascii=False,separators=(',',':'))
  log('  lines',nlines,'W',Wtot,'H',Hc)
  return L
def heNum(n):
  o=['','א','ב','ג','ד','ה','ו','ז','ח','ט'];t=['','י','כ','ל','מ','נ','ס','ע','פ','צ'];h=['','ק','ר','ש','ת','תק','תר','תש','תת','תתק']
  s=h[n//100]+t[(n%100)//10]+o[n%10]
  s=s.replace('יה','טו').replace('יו','טז')
  return (s[:-1]+'״'+s[-1]) if len(s)>1 else s+'׳'
def merge_sugs(sugs,minw=40):
  """פסקה קצרה מ-minw מילים מצטרפת לקודמת (חוץ מהראשונה)"""
  out=[]
  for s in sugs:
    if out and len(s['ix'])<minw and not s.get('hard'): out[-1]['ix']+=s['ix']
    else: out.append(s)
  return out
