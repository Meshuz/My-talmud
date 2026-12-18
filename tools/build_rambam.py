# python3 -I tools/build_rambam.py <dir of Wikisource Mishneh Torah json> data/rambam
# מפת משנה תורה לרמב״ם, ספר אהבה וספר זמנים (בקשת משולם, 18.12.2026; ספר אהבה נוסף בשביל הלכות קריאת שמע), באותה פריסה כמו מסכת בבלי:
#   כל הלכות = חטיבה (כולן בגובה זהה), כל פרק = אריח, כל הלכה = פסקה (״סוגיה״) שמתחילה בשורה חדשה.
# הנוסח: ויקיטקסט דרך ספריא (Wikisource Mishneh Torah, CC-BY-SA) — לא תורת אמת 363, שהיא CC-BY-NC.
# פלט: data/rambam/layout.json (גאומטריה, באותו פורמט כמו data/bavli/layout.json) + data/rambam/t/Rambam.json (שורות).
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import textmap as tm
SRC,OUT=sys.argv[1:3]
HILCHOT=[('Reading_the_Shema','הלכות קריאת שמע','ספר אהבה'),('Prayer_and_the_Priestly_Blessing','הלכות תפילה ונשיאת כפים','ספר אהבה'),
 ('Tefillin__Mezuzah_and_the_Torah_Scroll','הלכות תפילין ומזוזה וספר תורה','ספר אהבה'),('Fringes','הלכות ציצית','ספר אהבה'),('Blessings','הלכות ברכות','ספר אהבה'),
 ('Circumcision','הלכות מילה','ספר אהבה'),('The_Order_of_Prayer','סדר התפילות','ספר אהבה'),
 ('Sabbath','הלכות שבת'),('Eruvin','הלכות עירובין'),('Rest_on_the_Tenth_of_Tishrei','הלכות שביתת עשור'),
 ('Rest_on_a_Holiday','הלכות שביתת יום טוב'),('Leavened_and_Unleavened_Bread','הלכות חמץ ומצה'),('Shofar__Sukkah_and_Lulav','הלכות שופר וסוכה ולולב'),
 ('Sheqel_Dues','הלכות שקלים'),('Sanctification_of_the_New_Month','הלכות קידוש החודש'),('Fasts','הלכות תעניות'),('Scroll_of_Esther_and_Hanukkah','הלכות מגילה וחנוכה')]
def clean(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)).strip()
secs=[]
for f,he,*hd in HILCHOT:
  hd=hd[0] if hd else 'ספר זמנים'
  d=json.load(open(os.path.join(SRC,f+'.json'))); assert d['license']=='CC-BY-SA',f
  tiles=[]
  for ci,ch in enumerate(d['text']):
    paras=[]
    for hi,h in enumerate(ch):
      ws=clean(h).split()
      if not ws: continue
      paras.append({'t':('' if (f.startswith('Leavened') and ci==8) or f.startswith('The_Order') else 'הלכה '+tm.heNum(hi+1)+' · ')+' '.join(ws[:4]).rstrip('.:,')+'…','words':ws})
    if not paras: continue
    # בהלכות חמץ ומצה, הפרק האחרון בויקיטקסט הוא ״נוסח ההגדה״
    lab='נוסח ההגדה' if f.startswith('Leavened') and ci==8 else 'פרק '+tm.heNum(ci+1)
    tiles.append({'label':lab,'name':' '.join(paras[0]['words'][:4]).rstrip('.:,'),'paras':paras})
  secs.append({'he':he,'head':hd,'tiles':tiles})
  print(he,len(tiles),'פרקים',sum(len(t['paras']) for t in tiles),'הלכות',sum(len(p['words']) for t in tiles for p in t['paras']),'מילים',flush=True)
tm.prep(secs)
Ht=tm.choose_height(secs,1.6)
W,chs,lines=tm.build(secs,Ht)
os.makedirs(os.path.join(OUT,'t'),exist_ok=True)
L={'v':1,'kind':'rambam','chHead':'הלכות','strip':'הלכות ','short':'רמב״ם','hit':'ch','card':'label','desc':f"ספר אהבה וספר זמנים: {len(secs)} הלכות, {sum(len(x['tiles']) for x in secs)} פרקים: "+' · '.join(x['he'].replace('הלכות ','') for x in secs)+'. כל הלכות חטיבה, כל פרק אריח, וכל הלכה פסקה.','title':'משנה תורה לרמב״ם','W':W,'H':Ht,'LH':tm.LH,'CG':tm.CG,'BCW':tm.BCW,
   'source':'משנה תורה לרמב״ם — ויקיטקסט דרך ספריא (Wikisource Mishneh Torah), CC-BY-SA',
   'secs':[{'he':'ספר אהבה · ספר זמנים','x0':0,'x1':W}],
   'trs':[{'en':'Rambam','he':'ספר אהבה וספר זמנים','sd':'','x0':0,'x1':W,'y0':0,'y1':Ht,'chs':chs,'nl':len(lines)}]}
json.dump(L,open(os.path.join(OUT,'layout.json'),'w'),ensure_ascii=False,separators=(',',':'))
json.dump({'en':'Rambam','lines':lines,'am':[]},open(os.path.join(OUT,'t','Rambam.json'),'w'),ensure_ascii=False,separators=(',',':'))
print('W',W,'H',Ht,'lines',len(lines),'cols',[(c['nc'],c['cw']) for c in chs])
