# פריסת ״לבנים״ (משולם, 18.12.2026 10:24 + 11:53): חטיבות (סדר / ספר) זו לצד זו, כולן בגובה זהה;
# בכל חטיבה המסכתות (הלכות) באותו רוחב, זו מעל זו — כל מסכת ״לבנה״ מלאה, הגובה לפי הגודל;
# בתוך המסכת — הפרקים זה לצד זה, כל פרק חטיבה ברוחב משתנה, ועמודותיו מקצה לקצה של גובה המסכת
# (רוחב העמודה נבחר לכל פרק, אחיד בתוכו); בתוך הפרק הטקסט זורם, וכל משנה = אזור (פוליגון) שמתחיל בשורה חדשה.
# קלט: secs=[{he, trs:[{en,he,sd,W,chs:[{name,head?,tiles:[{label,name,sugs:[{t,ix}]}]}]}]}]; פלט: layout.json גרסה 2 + t/<en>.json
import json,os,math,heapq
import flowmap as fm
LH,CG,BCW=fm.LH,fm.CG,fm.BCW
P=BCW+CG
TP=10        # ריווח בראש אריח
TGX=110      # רווח אופקי בין אריחים בשורה (לפחות)
RGY=44       # רווח בין שורות אריחים בתוך פרק
BGY=150      # רווח בין פרקים
UGY=260      # רווח בין יחידות (מסכתות) בעמודה
UGX=260      # רווח בין עמודות של יחידות
SECG=600     # רווח בין חטיבות
ROWPEN=900   # ״קנס״ לכל שורה נוספת בפרק: עדיף שכל משניות הפרק יעמדו זו לצד זו
CHG=110     # רווח בין חטיבות הפרקים בתוך המסכת
CWS=list(range(200,301,10))   # רוחב העמודה של כל פרק — כדי שכל פרק ימלא את גובה המסכת (העמודות אחידות בתוך הפרק)
def prep(T):
  W=T['W']
  for ch in T['chs']:
    ss=[s for t in ch['tiles'] for s in t['sugs']]
    ch['ns']={cw:[len(fm.wrap(W,s['ix'],cw)) for s in ss] for cw in CWS}
def pick(ch,H):
  """לפרק בגובה H: רוחב עמודה ומספר עמודות — הרוחב הקטן ביותר, עם קנס על עמודה אחרונה ריקה"""
  best=None
  for cw in CWS:
    ns=ch['ns'][cw]; nc=fm.ncols(ns,H); tot=sum(ns)*LH+fm.SUGGAP*(len(ns)-1)
    w=nc*(cw+CG)-CG; fill=min(1,tot/(nc*H)); sc=w*(1+1.5*(1-fill))
    if best is None or sc<best[0]: best=(sc,cw,nc,w)
  return best[1:]
def unit(T,K):
  """מסכת = לבנה ברוחב K עמודות (משולם, 18.12.2026 11:53): הפרקים זה לצד זה (חטיבות ברוחב משתנה), בכל פרק עמודות
  לכל גובה המסכת; הגובה = הקטן ביותר שבו כל הפרקים נכנסים ברוחב המסכת"""
  n=len(T['chs']); TW=K*P-CG
  tot=max(sum(ch['ns'][CWS[0]])+len(ch['ns'][CWS[0]])*2 for ch in T['chs'])+4
  def fits(m): return sum(pick(ch,m*LH)[2] for ch in T['chs'])+(n-1)*CHG<=TW
  lo=2; hi=tot
  while lo<hi:
    m=(lo+hi)//2
    if fits(m): hi=m
    else: lo=m+1
  H=lo*LH; T['pk']=[pick(ch,H) for ch in T['chs']]
  return H
def cols_of(hs,HS):
  """יחידות החטיבה בעמודות (לפי הסדר, מלמעלה למטה) בגובה HS"""
  cols=[[]]; y=0
  for i,h in enumerate(hs):
    if cols[-1] and y+UGY+h>HS: cols.append([]); y=0
    y+=(UGY if cols[-1] else 0)+h; cols[-1].append(i)
  return cols
def build(secs,OUT,meta,K=16,AR=1.6,log=print,rowpen=None,KM=1.25):
  """K = רוחב מזערי (בעמודות); בכל חטיבה רוחב אחיד לכל המסכתות, רחב דיו למסכת עם הכי הרבה פרקים"""
  for S in secs:
    mc=max(len(T['chs']) for T in S['trs']); S['K']=max(K,math.ceil(mc*KM+(mc-1)*(CHG-CG)/P)); S['TW']=S['K']*P-CG
    for T in S['trs']: prep(T); T['h']=unit(T,S['K'])
  HS0=max(T['h'] for S in secs for T in S['trs'])
  best=None
  for q in range(0,400):
    HS=HS0*(1+q*0.01)
    C=[cols_of([T['h'] for T in S['trs']],HS) for S in secs]
    Wt=sum(len(c)*(S['TW']+UGX)-UGX for c,S in zip(C,secs))+(len(C)-1)*SECG; ar=Wt/HS
    sc=Wt*HS*(1+3*abs(math.log(ar/AR)))
    if best is None or sc<best[0]: best=(sc,HS,C,Wt,ar)
  _,HS,C,Wt,ar=best; HS=round(HS); log('  K',[S['K'] for S in secs],'HS',HS,'W',round(Wt),'AR',round(ar,2))
  os.makedirs(os.path.join(OUT,'t'),exist_ok=True)
  L=dict(meta); L.update({'v':2,'lay':'tiles','W':round(Wt),'H':HS,'LH':LH,'CG':CG,'BCW':BCW,'K':K,'secs':[],'trs':[]})
  xs=Wt; nlines=0
  for S,cl in zip(secs,C):
    TW=S['TW']; sw=len(cl)*(TW+UGX)-UGX; L['secs'].append({'he':S['he'],'x0':round(xs-sw),'x1':round(xs)})
    for k,col in enumerate(cl):
      ux1=xs-k*(TW+UGX); y=0
      for i in col:
        T=S['trs'][i]; tr=layout_unit(T,ux1,y,TW,OUT); L['trs'].append(tr); nlines+=tr['nl']; y+=T['h']+UGY
    xs-=sw+SECG
  json.dump(L,open(os.path.join(OUT,'layout.json'),'w'),ensure_ascii=False,separators=(',',':'))
  log('  lines',nlines,'W',L['W'],'H',HS)
  return L
def layout_unit(T,ux1,uy,TW,OUT):
  W=T['W']; ux0=ux1-TW
  tr={'en':T['en'],'he':T['he'],'sd':T.get('sd',''),'x0':round(ux0),'x1':round(ux1),'y0':round(uy),'y1':round(uy+T['h']),'chs':[]}
  tr['parts']=[[tr['x0'],tr['x1'],tr['y0'],tr['y1']]]
  lines=[]; tags=[]; am=[]; hastg=any(w[3] for w in W); H=T['h']; pk=T['pk']; n=len(pk)
  used=sum(p_[2] for p_ in pk); gap=(TW-used)/(n-1) if n>1 else 0; x=ux1 if n>1 else ux1-(TW-used)/2
  for ch,(cw,nc,wch) in zip(T['chs'],pk):
    ns=ch['ns'][cw]; lo=2; hi=H//LH   # הגובה המאוזן של הפרק: כל עמודותיו כמעט שוות
    while lo<hi:
      m=(lo+hi)//2
      if fm.ncols(ns,m*LH)<=nc: hi=m
      else: lo=m+1
    cap=lo*LH; PP=cw+CG
    c={'name':ch['name'],'x0':round(x-wch),'x1':round(x),'y0':round(uy),'y1':round(uy+cap),'cw':cw,'tiles':[]}; cx1=x; x-=wch+gap; y=uy
    if ch.get('head'): c['head']=ch['head']
    flat=[]; tls=[]
    for t in ch['tiles']:
      tl={'label':t['label'],'name':t['name'],'sugs':[]}; tls.append(tl)
      for s in t['sugs']: s['lines']=fm.wrap(W,s['ix'],cw); sg={'t':s['t'],'segs':[]}; tl['sugs'].append(sg); flat.append((s,sg))
    col=[0]
    def cb(k,yy):
      if k=='col': col[0]+=1; return
      si,li=k; s,sg=flat[si]; x1=round(cx1-col[0]*PP); Y=round(y+yy); sgs=sg['segs']
      if sgs and sgs[-1][0]==x1 and sgs[-1][1]+sgs[-1][2]*LH==Y: sgs[-1][2]+=1
      else: sgs.append([x1,Y,1])
      ix,wid=s['lines'][li]; li_=len(lines); lines.append(' '.join(W[q][0] for q in ix))
      if hastg:
        r=[]
        for q in ix:
          g_=W[q][3] or 'g'
          if r and r[-1][0]==g_: r[-1][1]+=1
          else: r.append([g_,1])
        tags.append(''.join(f'{a}{b}' for a,b in r))
      for qq,q in enumerate(ix):
        if W[q][1]: am.append([li_,qq,W[q][1]])
      if li==len(s['lines'])-1: sg['lw']=round(wid)
    nn=fm.place([s['lines'] for s,_ in flat],cap,cb)
    assert nn<=nc,(T['en'],ch['name'],nn,nc)
    for tl in tls:
      G=[g for sg in tl['sugs'] for g in sg['segs']]
      tl['x0']=min(g[0] for g in G)-cw; tl['x1']=max(g[0] for g in G)
      tl['y0']=min(g[1] for g in G); tl['y1']=max(g[1]+g[2]*LH for g in G)
      c['tiles'].append(tl)
    tr['chs'].append(c)
  tr['nl']=len(lines)
  out={'en':T['en'],'lines':lines,'am':am}
  if tags: out['tg']=tags
  json.dump(out,open(os.path.join(OUT,'t',T['en'].replace(' ','_')+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
  return tr
