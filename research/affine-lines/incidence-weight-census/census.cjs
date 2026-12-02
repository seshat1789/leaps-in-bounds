const fs=require('fs'),path=require('path');
const {setBracket,labels,colex}=require('../forbidden-deletions/canonical.cjs');
const {enumerate,verifierForParent,pairs}=require('../forbidden-deletions/extensions.cjs');
const {classify,decode,chambers,triples}=require('../ten-point-order-types/pencil.cjs').algebra(10);
const old=colex(labels.slice(0,9),3),records=new Map(),rows=fs.readFileSync(path.join(process.argv[2],'parents.jsonl'),'ascii').trim().split(/\r?\n/);
let all=0,raw=0;
for(const line of rows){
 const [w,pats]=JSON.parse(line), ok=new Set(pats),M=new Int8Array(1000);
 old.forEach(([a,b,c],i)=>setBracket(M,a,b,c,'-0+'.indexOf(w[i])-1));
 const check=verifierForParent(M);
 for(const s of enumerate(M)){
   all++;if(!ok.has(s.replace(/[+-]/g,'1')))continue;
   pairs.forEach(([a,b],i)=>setBracket(M,a,b,9,'-0+'.indexOf(s[i])-1));check();raw++;
   const word=w+s,arr=decode(word),{key,group}=classify(arr,true);
   if(records.has(key))continue;
   const marks=new Set(labels.map(i=>Math.min(...group.map(q=>q.perm[i])))).size;
   const {F,orbits}=chambers(arr,group);
   records.set(key,{word,key,marks,g:group.length,F,orbits});
 }
}
fs.writeFileSync(path.join(process.argv[2],'classes.jsonl'),[...records.values()].map(q=>JSON.stringify(q)).join('\n')+'\n');
console.log({parents:rows.length,all,raw,classes:records.size,marks:[...records.values()].reduce((s,r)=>s+r.marks,0),orbits:[...records.values()].reduce((s,r)=>s+r.orbits,0)});

