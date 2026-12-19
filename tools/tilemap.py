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
ORDG=340     # תוספת רווח בין שני סדרים שבאותה חטיבה (זרעים|מועד, קדשים|טהרות — משולם 19.12.2026)
ROWPEN=900   # ״קנס״ לכל שורה נוספת בפרק: עדיף שכל משניות הפרק יעמדו זו לצד זו
CHG=200     # רווח בין חטיבות הפרקים בתוך המסכת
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
def unit(T,TW):
  """מסכת = לבנה ברוחב TW (משולם, 18.12.2026 11:53): הפרקים זה לצד זה (חטיבות ברוחב משתנה), בכל פרק עמודות
  לכל גובה המסכת; הגובה = הקטן ביותר שבו כל הפרקים נכנסים ברוחב. מחזיר (גובה, בחירת רוחב ועמודות לכל פרק)"""
  m_=T.setdefault('memo',{})
  if TW in m_: return m_[TW]
  n=len(T['chs'])
  tot=max(sum(ch['ns'][CWS[0]])+len(ch['ns'][CWS[0]])*2 for ch in T['chs'])+4
  def fits(m): return sum(pick(ch,m*LH)[2] for ch in T['chs'])+(n-1)*CHG<=TW
  lo=2; hi=tot
  if not fits(hi): m_[TW]=None; return None
  while lo<hi:
    m=(lo+hi)//2
    if fits(m): hi=m
    else: lo=m+1
  H=lo*LH; m_[TW]=(H,[pick(ch,H) for ch in T['chs']]); return m_[TW]
def min_tw(T):
  mc=len(T['chs']); return mc*(CWS[0]+CG)-CG+(mc-1)*CHG
def sec_h(S,TW):
  hs=[unit(T,TW) for T in S['trs']]
  if any(h is None for h in hs): return float('inf')
  return sum(h[0] for h in hs)+(len(hs)-1)*UGY+nbound(S)*ORDG
def nbound(S):
  ts=S['trs']; return sum(1 for a,b in zip(ts,ts[1:]) if a.get('sd')!=b.get('sd'))
def sec_w(S,HS,step=20):
  """הרוחב הקטן ביותר (בצעדים של step) שבו כל מסכתות החטיבה, זו מעל זו, נכנסות בגובה HS"""
  lo=max(min_tw(T) for T in S['trs']); lo=int(math.ceil(lo/step)*step); hi=lo
  while sec_h(S,hi)>HS:
    hi*=2
    if hi>lo*64: return None
  while hi-lo>step:
    m=int(((lo+hi)//2)//step*step)
    if m<=lo: break
    if sec_h(S,m)<=HS: hi=m
    else: lo=m
  return hi if sec_h(S,lo)>HS else lo
def cols_of(hs,HS):
  """יחידות החטיבה בעמודות (לפי הסדר, מלמעלה למטה) בגובה HS"""
  cols=[[]]; y=0
  for i,h in enumerate(hs):
    if cols[-1] and y+UGY+h>HS: cols.append([]); y=0
    y+=(UGY if cols[-1] else 0)+h; cols[-1].append(i)
  return cols
def build(secs,OUT,meta,K=16,AR=1.6,log=print,rowpen=None,KM=None):
  """משולם, 18.12.2026 12:07: בכל חטיבה מסכת אחת לרוחב — המסכתות זו מעל זו ברוחב החטיבה; כל החטיבות באותו גובה,
  ורוחב כל חטיבה משתנה כדי שזה יתקיים (כמו בתנ״ך ובמשנה). HS נבחר כך שיחס הרוחב לגובה של המפה קרוב ל-AR."""
  for S in secs:
    for T in S['trs']: prep(T)
  def widths(HS):
    ws=[sec_w(S,HS) for S in secs]
    if any(w is None for w in ws): return None
    return ws
  hmin=max(sec_h(S,int(math.ceil(max(max(min_tw(T) for T in S['trs'])*8,40000)/20)*20)) for S in secs)
  hmax=max(sec_h(S,int(math.ceil(max(min_tw(T) for T in S['trs'])/20)*20)) for S in secs)
  lo,hi=hmin,hmax; best=None
  for _ in range(18):
    HS=(lo*hi)**.5; ws=widths(HS)
    if ws is None: lo=HS; continue
    Wt=sum(ws)+(len(ws)-1)*SECG; ar=Wt/HS; best=(HS,ws,Wt,ar) if best is None or abs(math.log(ar/AR))<abs(math.log(best[3]/AR)) else best
    if ar>AR: lo=HS
    else: hi=HS
  if best is None: HS=hmax; ws=widths(HS); Wt=sum(ws)+(len(ws)-1)*SECG; best=(HS,ws,Wt,Wt/HS)
  HS,ws,Wt,ar=best; HS=max(sec_h(S,w) for S,w in zip(secs,ws)); Wt=round(Wt)
  log('  widths',ws,'HS',round(HS),'W',Wt,'AR',round(Wt/HS,2))
  os.makedirs(os.path.join(OUT,'t'),exist_ok=True)
  L=dict(meta); L.update({'v':2,'lay':'tiles','W':Wt,'H':round(HS),'LH':LH,'CG':CG,'BCW':BCW,'K':K,'secs':[],'trs':[]})
  xs=Wt; nlines=0
  for S,TW in zip(secs,ws):
    L['secs'].append({'he':S['he'],'x0':round(xs-TW),'x1':round(xs)})
    n=len(S['trs']); sh=sec_h(S,TW); gy=UGY+((HS-sh)/(n-1) if n>1 else 0); y=0   # המסכתות ממלאות את גובה החטיבה
    for i,T in enumerate(S['trs']):
      if i and T.get('sd')!=S['trs'][i-1].get('sd'): y+=ORDG
      T['h'],T['pk']=unit(T,TW); tr=layout_unit(T,xs,y,TW,OUT); L['trs'].append(tr); nlines+=tr['nl']; y+=T['h']+gy
    xs-=TW+SECG
  json.dump(L,open(os.path.join(OUT,'layout.json'),'w'),ensure_ascii=False,separators=(',',':'))
  log('  lines',nlines,'W',L['W'],'H',L['H'])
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
