// שאיבת הפריסה של מפת התנ״ך שלי (RLAYOUT ב-open-tnk/map.html) ל-data/tanakh_layout.json. הרצה: שרת מקומי של open-tnk בפורט 8766, ואז node tools/export_tanakh_layout.js (כותב ל-/tmp/work/tanakh_layout.json).
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:860}});
await p.goto('http://localhost:8766/map.html?live=off&clean=off'); await p.waitForTimeout(12000);
for(let i=0;i<30;i++){ const n=await p.evaluate(()=>{let m=0;for(const s of RLAYOUT.sections)for(const u of s.units)for(const bk of u.books)for(const q of (bk.panels||[bk])) if(!q._glines) m++; return m;}); if(!n) break; await p.waitForTimeout(2000); }
const r=await p.evaluate(()=>{ const sw=meas(' ','text'), R=(x)=>Math.round(x);
 const out={W:R(RLAYOUT.world.w),H:R(RLAYOUT.world.h),LH:LINE_H,secs:[]};
 for(const s of RLAYOUT.sections){ const S={he:s.name,x0:R(s.x0),x1:R(s.x1),y0:R(s.y0),y1:R(s.y1),units:[]}; out.secs.push(S);
  for(const u of s.units){ const U={he:u.name,x0:R(u.x0),x1:R(u.x1),y0:R(u.y0),y1:R(u.y1),books:[]}; S.units.push(U);
   for(const bk of u.books){ const B={he:bk.name,slug:BOOKS[bk.bi].e,panels:[]}; U.books.push(B);
    for(const q of (bk.panels||[bk])){ const pitch=q.pitch||R_PITCH, gl=q._glines||[]; let missing=!q._glines;
     const P={he:bk.panels?q.name:'',x0:R(q.x0),x1:R(q.x1),y0:R(q.y0),y1:R(q.y1),pitch:+pitch.toFixed(2),cw:R(q.contentWidth),missing,L:[]};
     for(const ln of gl){ let nat=0; (ln.runs||[]).forEach((r,i)=>{ nat+=(i?sw:0)+r.w; }); const Wd=ln.wrapWidth||q.contentWidth;
       const k=(ln.runs&&ln.runs[0])?ln.runs[0].k:'text'; const w=(k==='text'&&nat>=Wd*.55&&ln.runs.length>1)?Wd:nat;
       P.L.push([ln.col,R(ln.y),R(w),k==='book'?2:k==='chap'?1:0,ln.c||0]); }
     B.panels.push(P); } } } }
 return out; });
fs.writeFileSync('/tmp/work/tanakh_layout.json',JSON.stringify(r)); 
let miss=0,n=0; r.secs.forEach(s=>s.units.forEach(u=>u.books.forEach(b=>b.panels.forEach(p=>{n++; if(p.missing) miss++;}))));
console.log('panels',n,'missing',miss,'W',r.W,'H',r.H); await b.close();})();
