const fs=require('fs'),path=require('path');
const {classify,decode}=require('../../ten-point-order-types/pencil.cjs').algebra(10);
const read=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const index=rows=>new Map(rows.map(r=>[r.key,r]));
const all=index(read(path.join(__dirname,'classes.jsonl'))), small=index(read(process.argv[2]));
const fields={};const sum=rs=>[rs.length,rs.reduce((s,r)=>s+r.marks,0),rs.reduce((s,r)=>s+r.orbits,0)];
if(all.size!==123||small.size!==118)throw Error('Incorrect catalogue sizes');
for(const [key,r] of small) {
 const t=all.get(key);if(!t||['g','marks','F','orbits'].some(k=>r[k]!==t[k]))throw Error('Small-flat mismatch');
}
const long=new Set();
for(const row of read(process.argv[3])){
 const {key}=classify(decode(row.word),false),r=all.get(key);
 if(!r||small.has(key)||long.has(key)||r.marks!==row.marks)throw Error('Long-flat mismatch');
 long.add(key);(fields[row.field]??=[]).push(r);
}
if(long.size!==5)throw Error('Five long-flat classes expected');
const report={all:sum([...all.values()]),small:sum([...small.values()]),long:Object.fromEntries(Object.entries(fields).map(([k,rs])=>[k,sum(rs)]))};
const crypto=require('crypto');
report.sha256=crypto.createHash('sha256').update([...all.values()].sort((a,b)=>a.key<b.key?-1:1).map(r=>[r.key,r.g,r.marks,r.F,r.orbits].join(' ')+'\n').join('')).digest('hex');
fs.writeFileSync(path.join(__dirname,'result.json'),JSON.stringify(report,null,2)+'\n');console.log(report);
