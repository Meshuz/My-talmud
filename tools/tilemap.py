# פריסת ״אריחים״ — העיקרון של המשנה, בכל רמה (משולם, 18.12.2026: ״שומרים על אריח מלא לכל מסכת … הרוחב נשאר קבוע,
# הגובה משתנה״; מחליף את tools/flowmap.py בבבלי, בירושלמי וברמב״ם):
#   חטיבות (סדר / ספר) זו לצד זו, כולן בגובה זהה, ולכן מספר העמודות שלהן משתנה;
#   בכל חטיבה — אריח מלא לכל יחידה (מסכת / הלכות), כולם באותו רוחב (K עמודות טקסט), והגובה לפי גודל היחידה;
#   בתוך היחידה — ״חטיבות פנימיות״ (פרקים) זו מתחת לזו, ברוחב היחידה;
#   בתוך הפרק — אריח לכל משנה (או לכל פרק ברמב״ם), זה לצד זה בשורה, כולם בגובה השורה, ומספר העמודות של כל אריח
#   לפי אורכו (המשנה והגמרא שאחריה); פרק עם הרבה אריחים — בכמה שורות;
#   בתוך האריח — הפסקאות (סוגיות / הלכות) בעמודות.
# אותו קלט כמו flowmap: secs=[{he, trs:[{en,he,sd,W,chs:[{name,head?,tiles:[{label,name,sugs:[{t,ix}]}]}]}]}]
# אותו פלט (layout.json גרסה 2 + t/<en>.json), ובו גם x0/x1 לכל אריח, ופרק = מלבן ברוחב היחידה.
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
def prep(T):
  W=T['W']
  for ch in T['chs']:
    for t in ch['tiles']: t['ln']={BCW:[len(fm.wrap(W,s['ix'],BCW)) for s in t['sugs']]}
def th(t,nc): return fm.tile_h(t,nc,BCW)
def row_fit(ts,TW):
  """אריחים בשורה אחת: כל אחד עמודה, ואז עמודה נוספת לגבוה ביותר כל עוד יש מקום. מחזיר (גובה, עמודות) או None"""
  n=len(ts); used=n*P-CG+(n-1)*(TGX-CG)
  if used>TW: return None
  cols=[1]*n; h=[(-th(t,1),i) for i,t in enumerate(ts)]; heapq.heapify(h)
  while used+P<=TW:
    _,i=heapq.heappop(h); cols[i]+=1; used+=P; heapq.heappush(h,(-th(ts[i],cols[i]),i))
  return max(th(t,c) for t,c in zip(ts,cols)),cols
def band(ch,TW,ROWPEN=ROWPEN):
  """פרק: חלוקת האריחים לשורות (רצופות) שממזערת את גובה הפרק"""
  ts=ch['tiles']; n=len(ts); INF=float('inf'); D=[INF]*(n+1); Pv=[0]*(n+1); D[0]=0; R={}
  for j in range(1,n+1):
    for i in range(j-1,-1,-1):
      f=row_fit(ts[i:j],TW)
      if f is None: break
      v=D[i]+TP+f[0]+(RGY+ROWPEN if i>0 else 0)
      if v<D[j]: D[j]=v; Pv[j]=i; R[(i,j)]=f
  rows=[]; j=n
  while j>0: i=Pv[j]; rows.append((i,j,R[(i,j)])); j=i
  rows=rows[::-1]
  return sum(TP+f[0] for _,_,f in rows)+(len(rows)-1)*RGY,rows
def unit(T,TW,rp=ROWPEN):
  bs=[band(ch,TW,rp) for ch in T['chs']]
  return sum(b[0] for b in bs)+(len(bs)-1)*BGY,bs
def cols_of(hs,HS):
  """יחידות החטיבה בעמודות (לפי הסדר, מלמעלה למטה) בגובה HS"""
  cols=[[]]; y=0
  for i,h in enumerate(hs):
    if cols[-1] and y+UGY+h>HS: cols.append([]); y=0
    y+=(UGY if cols[-1] else 0)+h; cols[-1].append(i)
  return cols
def build(secs,OUT,meta,K=16,AR=1.6,log=print,rowpen=ROWPEN):
  TW=K*P-CG
  for S in secs:
    for T in S['trs']:
      prep(T); T['h'],T['bs']=unit(T,TW,rowpen)
  HS0=max(T['h'] for S in secs for T in S['trs']); tot=sum(T['h']*(TW+UGX) for S in secs for T in S['trs'])
  best=None
  for q in range(0,400):
    HS=HS0*(1+q*0.01)
    C=[cols_of([T['h'] for T in S['trs']],HS) for S in secs]
    Wt=sum(len(c)*(TW+UGX)-UGX for c in C)+(len(C)-1)*SECG; ar=Wt/HS
    sc=Wt*HS*(1+3*abs(math.log(ar/AR)))
    if best is None or sc<best[0]: best=(sc,HS,C,Wt,ar)
  _,HS,C,Wt,ar=best; HS=round(HS); log('  K',K,'TW',TW,'HS',HS,'W',round(Wt),'AR',round(ar,2))
  os.makedirs(os.path.join(OUT,'t'),exist_ok=True)
  L=dict(meta); L.update({'v':2,'lay':'tiles','W':round(Wt),'H':HS,'LH':LH,'CG':CG,'BCW':BCW,'K':K,'secs':[],'trs':[]})
  xs=Wt; nlines=0
  for S,cl in zip(secs,C):
    sw=len(cl)*(TW+UGX)-UGX; L['secs'].append({'he':S['he'],'x0':round(xs-sw),'x1':round(xs)})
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
  lines=[]; tags=[]; am=[]; hastg=any(w[3] for w in W); y=uy
  for ch,(bh,rows) in zip(T['chs'],T['bs']):
    c={'name':ch['name'],'x0':round(ux0),'x1':round(ux1),'y0':round(y),'y1':round(y+bh),'cw':BCW,'tiles':[]}
    if ch.get('head'): c['head']=ch['head']
    ry=y
    for ri,(i,j,(h,cols)) in enumerate(rows):
      if ri: ry+=RGY
      ts=ch['tiles'][i:j]; n=len(ts); used=sum(cols)*P-CG+(n-1)*(TGX-CG); gap=TGX+((TW-used)/(n-1) if n>1 else 0)
      x=ux1
      for t,nc in zip(ts,cols):
        tw=nc*P-CG; cap=h
        for s_ in t['sugs']: s_['lines']=fm.wrap(W,s_['ix'],BCW)
        tl={'label':t['label'],'name':t['name'],'x0':round(x-tw),'x1':round(x),'y0':round(ry),'y1':round(ry+TP+h),'sugs':[]}
        yb=ry+TP; col=[0]; sg=[{'t':s['t'],'segs':[]} for s in t['sugs']]; cx=x
        def cb(k,yy,t=t,sg=sg,col=col,cx=cx,yb=yb):
          if k=='col': col[0]+=1; return
          si,li=k; s=t['sugs'][si]; x1=round(cx-col[0]*P); Y=round(yb+yy); sgs=sg[si]['segs']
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
          if li==len(s['lines'])-1: sg[si]['lw']=round(wid)
        nused=fm.place([s_['lines'] for s_ in t['sugs']],cap,cb)
        assert nused<=nc,(T['en'],ch['name'],nused,nc)
        tl['sugs']=sg; c['tiles'].append(tl); x-=tw+gap
      ry+=TP+h
    tr['chs'].append(c); y+=bh+BGY
  tr['nl']=len(lines)
  out={'en':T['en'],'lines':lines,'am':am}
  if tags: out['tg']=tags
  json.dump(out,open(os.path.join(OUT,'t',T['en'].replace(' ','_')+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
  return tr
