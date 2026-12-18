# שמות הפרקים ונושאיהם מוויקיפדיה (״פרקי המסכת״ בערך של כל מסכת) → data/chapters.json
# קודם fetch_chapters.py (שומר את קוד הערכים ב-raw/), ואז הסקריפט הזה, מתוך אותה תיקייה.
import json,re,os
d=json.load(open('data_mishna.json'))
NIK=re.compile('[\u0591-\u05C7]')
def strip_refs(x):
    for _ in range(3): x=re.sub(r'\{\{הערה\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}','',x)
    x=re.sub(r'<ref[^>]*/>','',x); x=re.sub(r'<ref[^>]*>.*?</ref>','',x,flags=re.S)
    return x
def clean(x):
    x=re.sub(r'\{\{[^{}]*\}\}','',x)
    x=re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',x)
    x=x.replace("'''",'').replace("''",'')
    return re.sub(r'\s+',' ',x).strip()
def cname(n):
    n=NIK.sub('',clean(n))
    n=re.sub(r'\([^)]*\)','',n); n=re.sub(r'\(.*','',n); n=n.rstrip('?'); n=re.sub(r'\s*ו?בו\s+[^\s]+(\s+[^\s]+)?\s+משניות','',n); n=re.sub(r'\s*נקרא גם.*','',n)
    n=re.sub(r'^פרק\s+','',n); n=re.split(r'\s*[-–—:]\s*',n)[0]
    return n.strip(' .,"״׳\'')
def ctopic(t):
    t=clean(t); t=re.sub(r'^[\s\-–—:,.]+','',t); t=re.sub(r'^\([^)]*\)\s*[-–—]?\s*','',t)
    t=re.sub(r'^\)\s*','',t); t=re.sub(r'^\([^)]*\)\s*','',t); t=re.sub(r'^ו?בו\s+\S+(\s+\S+)?\s+משניות\s*','',t); t=re.sub(r'^[\s\-–—:,.]+','',t)
    t=re.sub(r'^נקרא גם.*','',t)
    t=re.sub(r'^(הפרק|פרק זה|בפרק זה)\s+','',t); t=re.sub(r'^(עוסקים|עוסק|עוסקת|דן|דנה)\s+(בעיקר\s+|בהרחבה\s+)?ב','',t); t=re.sub(r'^מדבר על\s+','',t)
    t=re.split(r'(?<=[^\s"״\'])\.\s|;\s',t)[0].strip(' .')
    if len(t)>75:
        cut=t[:75]; i=max(cut.rfind(','),cut.rfind(' ו'))
        t=(cut[:i] if i>30 else cut[:cut.rfind(' ')])+'…'
    return t
out={}; rep=[]
for t in d['tractates']:
    he=t['he']; n=len(t['ch']); s=strip_refs(open(f'raw/{he}.txt').read())
    items=None
    for m in re.finditer(r'\n(==+)([^=\n]*פרק[^=\n]*)\1[ \t]*\n(.*?)(?=\n==|\Z)',s,re.S):
        it=[l[1:].strip() for l in m.group(3).split('\n') if re.match(r'[#*]\s*\'\'\'|#[^#*:]',l)]
        if len(it)>=2: items=it; break
    if not items: rep.append((he,'none')); continue
    rows=[]
    for it in items:
        m=re.match(r"\s*'''(.*?)'''(.*)",it)
        if m: rows.append([cname(m.group(1)),ctopic(m.group(2))])
        else:
            c=clean(it); p=re.split(r'\s*[-–—]\s+|:\s+',c,maxsplit=1); rows.append([cname(p[0]),ctopic(p[1]) if len(p)>1 else ''])
    if len(rows)!=n: rep.append((he,f'{len(rows)} vs {n}'))
    if he=='אבות' and len(rows)==5: rows.append(['קנין תורה',''])
    out[he]=rows[:n]
json.dump(out,open('chapters2.json','w'),ensure_ascii=False,indent=0)
print(rep)
for k in ['עירובין','פסחים','סנהדרין','שבועות','עדיות','סוטה','אהלות','יבמות','תרומות','בבא בתרא']:
    print(k,json.dumps(out.get(k,[])[:4],ensure_ascii=False))

# ניקוי אחרון וכתיבה
d=out
for k,v in d.items():
    for r in v:
        t=re.sub(r'^במסכת בתלמוד בבלי מכונה .*?[–-]\s*','',r[1]); t=re.sub(r'\s*\([^)]*\)','',t); t=re.sub(r'\s+',' ',t).strip(' ,'); r[1]=t.replace(' ,',',')
d['הוריות'][2]=['כהן משיח שחטא',re.sub(r'^שחטא\s*[-–]?\s*','',d['הוריות'][2][1]).strip(' -–')]
json.dump({'source':'ויקיפדיה העברית, הערכים על מסכתות המשנה (״פרקי המסכת״), CC BY-SA 4.0; עובד וקוצר','retrieved':'2026-12-18','t':d},open('chapters.json','w'),ensure_ascii=False,separators=(',',':'))
