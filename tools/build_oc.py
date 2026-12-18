# python3 -I tools/build_oc.py tur|sa <source json> <schema json of Shulchan Arukh, Orach Chayim> data/<tur|sa>
# מפת טור אורח חיים / שולחן ערוך אורח חיים (בקשת משולם, 18.12.2026), באותה פריסה כמו ספר זמנים לרמב״ם:
#   כל ״הלכות״ = חטיבה (כולן בגובה זהה), כל סימן = אריח, כל סעיף = פסקה; בטור — הסימן כולו פסקה אחת (כך במהדורה).
# החלוקה להלכות: מבנה ״Topic״ של ספריא לשולחן ערוך אורח חיים (29 הלכות; אותו מספור סימנים בטור).
# שם כל סימן: הכותרת המודגשת בשולחן ערוך (״דין השכמת הבוקר״).
# נוסחים (נחלת הכלל): טור — Vilna 1923 (NLI); שולחן ערוך — Maginei Eretz, Lemberg 1893 (NLI). לא תורת אמת 363 (CC-BY-NC).
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import textmap as tm
KIND,SRC,SCH,OUT=sys.argv[1:5]
SA_SRC=os.environ.get('SA_SRC',SRC)
def clean(s):
  s=re.sub(r'<b>.*?</b>(<br>)?','',s) if s.startswith('<b>') else s
  return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
sch=json.load(open(SCH)); groups=[]
for n in sch['alts']['Topic']['nodes']:
  a,b=map(int,n['wholeRef'].split()[-1].split('-')); groups.append((a,b,n['heTitle']))
sa=json.load(open(SA_SRC)); assert sa.get('license')=='Public Domain'
names=[]
for s in sa['text']:
  m=re.match(r'<b>(.*?)</b>',s[0]) if s else None
  nm=re.sub(r'[.,]?\s*ו?ב[וה] (סעיף אחד|[א-ת"״׳\']+ סעיפ(ים|ות)?|סעיפ(ים|ות)? [א-ת"״׳\']+)\.?:?$','',m.group(1)).strip().rstrip('.:,') if m else ''
  names.append(nm)
if KIND=='tur':
  d=json.load(open(SRC)); assert d.get('license')=='Public Domain'; text=d['text']['Orach Chayim']['']
  title,he,en='ארבעה טורים','טור אורח חיים','Tur_OC'
  source='ארבעה טורים, אורח חיים — דפוס וילנא תרפ״ג (ספריא; הספרייה הלאומית), נחלת הכלל'
else:
  text=sa['text']; title,he,en='שולחן ערוך','שולחן ערוך אורח חיים','SA_OC'
  source='שולחן ערוך, אורח חיים, עם הגהות הרמ״א — מגיני ארץ, למברג תרנ״ג (ספריא; הספרייה הלאומית), נחלת הכלל'
# שלוש חטיבות (כמו הסדרים במשנה): ימות החול, שבת, מועדים. בכל חטיבה — אריח לכל ״הלכות״, ובו הסימנים
# כפסקאות (כל סימן מתחיל בשורה חדשה, עם פוליגון ושם); אחרת 29 חטיבות שוות גובה — רובן עמודה אחת חצי ריקה.
PARTS=[(1,241,'תפילה וברכות'),(242,416,'שבת ועירובין'),(417,697,'ראש חודש ומועדים')]
secs=[]
for p0,p1,ph in PARTS:
  tiles=[]
  for a,b,gh in groups:
    if not p0<=a<=p1: continue
    paras=[]
    for si in range(a,b+1):
      ws=[w for p in text[si-1] for w in clean(p).split()]
      if not ws: continue
      paras.append({'t':'סימן '+tm.heNum(si)+' · '+(names[si-1] or ' '.join(ws[:4])),'words':ws})
    tiles.append({'label':'סימנים '+tm.heNum(a)+'–'+tm.heNum(b),'name':gh,'paras':paras})
  secs.append({'he':ph,'tiles':tiles})
print(he,len(secs),'חטיבות',sum(len(s['tiles']) for s in secs),'הלכות',sum(len(t['paras']) for s in secs for t in s['tiles']),'סימנים',sum(len(p['words']) for s in secs for t in s['tiles'] for p in t['paras']),'מילים',flush=True)
tm.prep(secs)
Ht=tm.choose_height(secs,float(os.environ.get('AR',1.6)))
W,chs,lines=tm.build(secs,Ht)
os.makedirs(os.path.join(OUT,'t'),exist_ok=True)
L={'v':1,'kind':'rambam','chHead':'אורח חיים','short':he,'hit':'sug','card':'name','desc':f"{len(secs)} חטיבות ({' · '.join(x['he'] for x in secs)}), {sum(len(x['tiles']) for x in secs)} הלכות, {sum(len(t['paras']) for x in secs for t in x['tiles'])} סימנים. כל חטיבה עמודות בגובה שווה, כל הלכות אריח, וכל סימן פסקה עם שמו.",'title':title,'W':W,'H':Ht,'LH':tm.LH,'CG':tm.CG,'BCW':tm.BCW,'source':source,
   'secs':[{'he':he,'x0':0,'x1':W}],
   'trs':[{'en':en,'he':he,'sd':'','x0':0,'x1':W,'y0':0,'y1':Ht,'chs':chs,'nl':len(lines)}]}
json.dump(L,open(os.path.join(OUT,'layout.json'),'w'),ensure_ascii=False,separators=(',',':'))
json.dump({'en':en,'lines':lines,'am':[]},open(os.path.join(OUT,'t',en+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
print('W',W,'H',Ht,'lines',len(lines),'cols',[(c['nc'],c['cw']) for c in chs])
