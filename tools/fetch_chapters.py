# מוריד את קוד הוויקי של ערך כל מסכת ל-raw/ (בקצב איטי). data_mishna.json = העתק של data/mishna.json
import json,urllib.parse,subprocess,time,os,sys
d=json.load(open('data_mishna.json'))
alias={'מדות':'מסכת מידות','קינים':'מסכת קינים','אהלות':'מסכת אהלות','מקואות':'מסכת מקוואות','נדה':'מסכת נידה','בכורות':'מסכת בכורות','עוקצים':'מסכת עוקצים','ידים':'מסכת ידיים'}
for t in d['tractates']:
    he=t['he']; fn=f'raw/{he}.txt'
    if os.path.exists(fn) and os.path.getsize(fn)>2000: continue
    title=alias.get(he,'מסכת '+he)
    url='https://he.wikipedia.org/w/index.php?title='+urllib.parse.quote(title.replace(' ','_'))+'&action=raw&redirect=yes'
    for a in range(4):
        r=subprocess.run(['curl','-sL','-A','MishnaMapBot/1.0 (educational map; low volume)',url],capture_output=True,text=True).stdout
        if r.startswith('You are making') or '<html' in r[:500] or '#logo' in r[:800]: time.sleep(25); continue
        break
    if r.startswith('#REDIRECT') or r.startswith('#הפניה'):
        import re; tgt=re.search(r'\[\[([^\]|#]+)',r).group(1)
        url='https://he.wikipedia.org/w/index.php?title='+urllib.parse.quote(tgt.replace(' ','_'))+'&action=raw'; time.sleep(3)
        r=subprocess.run(['curl','-sL','-A','MishnaMapBot/1.0 (educational map; low volume)',url],capture_output=True,text=True).stdout
    open(fn,'w').write(r); print(he,len(r),flush=True); time.sleep(3)
