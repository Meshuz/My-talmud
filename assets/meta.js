/* נתוני־על לכל מסכת: גמרא בבלית (מספר הדף האחרון), ירושלמי, ונושא.
   הכיסוי ברמת מסכת. חלקיות ידועה: בבלי תמיד על פרקים א, ב, ד; ירושלמי נדה על פרקים א–ג. */
const SEDER_COLORS=['#7f9a7c','#d2a03a','#b9603f','#3f6688','#6d3b57','#8fa9c0'];
const SEDER_NAMES=['זרעים','מועד','נשים','נזיקין','קדשים','טהרות'];
const BAVLI={Berakhot:64,Shabbat:157,Eruvin:105,Pesachim:121,Yoma:88,Sukkah:56,Beitzah:40,'Rosh Hashanah':35,"Ta'anit":31,Taanit:31,Megillah:32,'Moed Katan':29,Chagigah:27,
 Yevamot:122,Ketubot:112,Nedarim:91,Nazir:66,Sotah:49,Gittin:90,Kiddushin:82,'Bava Kamma':119,'Bava Metzia':119,'Bava Batra':176,Sanhedrin:113,Makkot:24,Shevuot:49,'Avodah Zarah':76,Horayot:14,
 Zevachim:120,Menachot:110,Chullin:142,Bekhorot:61,Arakhin:34,Temurah:34,Keritot:28,Meilah:22,Tamid:9,Niddah:73};
const BAVLI_CH={Tamid:[1,2,4]};
const YERUSH=new Set(['Berakhot','Peah','Demai','Kilayim','Sheviit','Terumot','Maasrot','Maaser Sheni','Challah','Orlah','Bikkurim',
 'Shabbat','Eruvin','Pesachim','Shekalim','Yoma','Sukkah','Beitzah','Rosh Hashanah','Taanit','Megillah','Moed Katan','Chagigah',
 'Yevamot','Ketubot','Nedarim','Nazir','Sotah','Gittin','Kiddushin','Bava Kamma','Bava Metzia','Bava Batra','Sanhedrin','Makkot','Shevuot','Avodah Zarah','Horayot','Niddah']);
const YERUSH_CH={Niddah:[1,2,3]};
const TOPICS={pray:['תפילה וברכות','#3f6688'],land:['ארץ וחקלאות','#7f9a7c'],time:['שבת ומועדים','#d2a03a'],temple:['מקדש וקרבנות','#6d3b57'],
 family:['משפחה ואישות','#b9603f'],vows:['נדרים ונזירות','#e08a6d'],law:['משפט וחברה','#2a2e33'],trad:['מסורת ומוסר','#874A24'],food:['מאכלות','#8e856e'],pure:['טומאה וטהרה','#8fa9c0']};
const TOPIC_OF={Berakhot:'pray',Shabbat:'time',Eruvin:'time',Pesachim:'time',Shekalim:'temple',Yoma:'temple',Sukkah:'time',Beitzah:'time','Rosh Hashanah':'time',Taanit:'time',Megillah:'time','Moed Katan':'time',Chagigah:'temple',
 Yevamot:'family',Ketubot:'family',Nedarim:'vows',Nazir:'vows',Sotah:'family',Gittin:'family',Kiddushin:'family',
 'Bava Kamma':'law','Bava Metzia':'law','Bava Batra':'law',Sanhedrin:'law',Makkot:'law',Shevuot:'law',Eduyot:'trad','Avodah Zarah':'law','Pirkei Avot':'trad',Horayot:'law',
 Zevachim:'temple',Menachot:'temple',Chullin:'food',Bekhorot:'temple',Arakhin:'temple',Temurah:'temple',Keritot:'temple',Meilah:'temple',Tamid:'temple',Middot:'temple',Kinnim:'temple',Niddah:'family'};
/* פסחים ה–ט: קרבן הפסח, לא חמץ ומצה */
const TOPIC_CH={Pesachim:{5:'temple',6:'temple',7:'temple',8:'temple',9:'temple'}};
function topicOf(en,s,c){ const o=TOPIC_CH[en]; if(o&&o[c]) return o[c]; return TOPIC_OF[en]||(s===0?'land':s===5?'pure':'law'); }
function hasBavli(en,c){ if(!(en in BAVLI)) return false; const l=BAVLI_CH[en]; return !l||l.includes(c); }
function hasYer(en,c){ if(!YERUSH.has(en)) return false; const l=YERUSH_CH[en]; return !l||l.includes(c); }
const KINDS={d:['מחלוקת','#3f6688'],s:['מעשה','#b9603f'],v:['מקרא','#d2a03a'],p:['סתם משנה','#cfc8bb']};
function heNum(n){ const o=['','א','ב','ג','ד','ה','ו','ז','ח','ט'],t=['','י','כ','ל','מ','נ','ס','ע','פ','צ'];
  if(n===15) return 'ט״ו'; if(n===16) return 'ט״ז'; let s=''; if(n>=100){s+='ק';n-=100;} s+=t[Math.floor(n/10)]+o[n%10];
  return s.length>1? s.slice(0,-1)+'״'+s.slice(-1) : s+'׳'; }
function slug(en){ return en.toLowerCase().replace(/[^a-z]+/g,'-'); }
const NIKUD=/[\u0591-\u05C7]/g;
function plainHe(t){ return t.replace(NIKUD,'').replace(/\u05BE/g,' '); }
