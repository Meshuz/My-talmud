// לוחות הלימוד היומי מתוך @hebcal/learning (BSD-2-Clause), לשימוש tools/build_yomi.py.
// הרצה: בתיקייה עם npm i @hebcal/learning @hebcal/core —  node yomi_tables.mjs > /tmp/yomi_tables.json
import bavli from './node_modules/@hebcal/learning/dist/esm/bavli.json.js';
import mt from './node_modules/@hebcal/learning/dist/esm/mishnehTorah.json.js';
import shek from './node_modules/@hebcal/learning/dist/esm/shekalimDafYomiMap.json.js';
import {DafYomi} from './node_modules/@hebcal/learning/dist/esm/dafYomiBase.js';
import {MishnaYomiIndex} from './node_modules/@hebcal/learning/dist/esm/mishnaYomiBase.js';
import {dailyRambam1} from './node_modules/@hebcal/learning/dist/esm/rambam1Base.js';
import {dailyRambam3} from './node_modules/@hebcal/learning/dist/esm/rambam3Base.js';
const mi=new MishnaYomiIndex();
const chk={};
for(const s of ['2026-12-19','2027-03-01','2025-01-05','2027-06-07','2027-06-08']){ const d=new Date(s+'T12:00:00'); const df=new DafYomi(d);
  chk[s]={daf:[df.getName(),df.getBlatt()],mishna:mi.lookup(d),r1:dailyRambam1(d),r3:dailyRambam3(d)}; }
console.log(JSON.stringify({bavli,mt,shek,chk}));
