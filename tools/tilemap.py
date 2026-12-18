# פריסת ״אריחים״ — העיקרון של המשנה, בכל רמה (משולם, 18.12.2026: ״שומרים על אריח מלא לכל מסכת … הרוחב נשאר קבוע,
# הגובה משתנה״; מחליף את tools/flowmap.py בבבלי, בירושלמי וברמב״ם):
#   חטיבות (סדר / ספר) זו לצד זו, כולן בגובה זהה, ולכן מספר העמודות שלהן משתנה;
#   בכל חטיבה — אריח מלא לכל יחידה (מסכת / הלכות), כולם באותו רוחב (K עמודות טקסט), והגובה לפי גודל היחידה;
#   בתוך היחידה — ״חטיבות פנימיות״ (פרקים) זו מתחת לזו, ברוחב היחידה;
#   בתוך הפרק — הטקסט זורם ברציפות על פני כל העמודות, כמו מסכת במפת המשנה (משולם, 18.12.2026 11:06: ״תראה איזה יופי
#   המשנה״ — האריחים הנפרדים נראו קרועים): גובה הפרק = הקטן ביותר שבו הכל נכנס ב-K עמודות, ולכן הפרק מלבן מלא;
#   כל משנה (או פרק ברמב״ם) = אזור בזרימה שמתחיל בשורה חדשה, עם פוליגון ותווית; הפסקאות (סוגיות / הלכות) בתוכו.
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
def prep(T,K):
  """כל פרק — טקסט רציף על פני K העמודות של המסכת, כמו מסכת במפת המשנה (משולם, 18.12.2026, 11:06: ״תראה איזה יופי המשנה״):
  גובה הפרק = הגובה הקטן ביותר שבו כל הטקסט נכנס ב-K עמודות, ולכן כל העמודות מלאות כמעט עד הסוף;
  משנה (אריח) ופסקה (סוגיה) מתחילות בשורה חדשה, והאריח הוא אזור בזרימה (פוליגון), לא מלבן נפרד."""
  W=T['W']; T['hs']=[]
  for ch in T['chs']:
    ls=[]
    for t in ch['tiles']:
      for s in t['sugs']: s['lines']=fm.wrap(W,s['ix'],BCW); ls.append(s['lines'])
    ch['ls']=ls; tot=sum(len(x) for x in ls)
    lo=1; hi=tot+2
    while lo<hi:
      m=(lo+hi)//2
      if fm.place(ls,m*LH)<=K: hi=m
      else: lo=m+1
    ch['cap']=lo*LH; T['hs'].append(lo*LH)
def unit(T,TW,rp=None):
  return sum(T['hs'])+(len(T['hs'])-1)*BGY,None
def cols_of(hs,HS):
  """יחידות החטיבה בעמודות (לפי הסדר, מלמעלה למטה) בגובה HS"""
  cols=[[]]; y=0
  for i,h in enumerate(hs):
    if cols[-1] and y+UGY+h>HS: cols.append([]); y=0
    y+=(UGY if cols[-1] else 0)+h; cols[-1].append(i)
  return cols
K_=[16]
def build(secs,OUT,meta,K=16,AR=1.6,log=print,rowpen=ROWPEN):
  K_[0]=K; TW=K*P-CG
  for S in secs:
    for T in S['trs']:
      prep(T,K); T['h'],T['bs']=unit(T,TW,rowpen)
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
  for ch in T['chs']:
    cap=ch['cap']; c={'name':ch['name'],'x0':round(ux0),'x1':round(ux1),'y0':round(y),'y1':round(y+cap),'cw':BCW,'tiles':[]}
    if ch.get('head'): c['head']=ch['head']
    flat=[]; tls=[]
    for t in ch['tiles']:
      tl={'label':t['label'],'name':t['name'],'sugs':[]}; tls.append(tl)
      for s in t['sugs']: sg={'t':s['t'],'segs':[]}; tl['sugs'].append(sg); flat.append((s,sg))
    col=[0]
    def cb(k,yy):
      if k=='col': col[0]+=1; return
      si,li=k; s,sg=flat[si]; x1=round(ux1-col[0]*P); Y=round(y+yy); sgs=sg['segs']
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
    n=fm.place([s['lines'] for s,_ in flat],cap,cb)
    assert n<=K_[0],(T['en'],ch['name'],n)
    for tl in tls:
      G=[g for sg in tl['sugs'] for g in sg['segs']]
      tl['x0']=min(g[0] for g in G)-BCW; tl['x1']=max(g[0] for g in G)
      tl['y0']=min(g[1] for g in G); tl['y1']=max(g[1]+g[2]*LH for g in G)
      c['tiles'].append(tl)
    tr['chs'].append(c); y+=cap+BGY
  tr['nl']=len(lines)
  out={'en':T['en'],'lines':lines,'am':am}
  if tags: out['tg']=tags
  json.dump(out,open(os.path.join(OUT,'t',T['en'].replace(' ','_')+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
  return tr
