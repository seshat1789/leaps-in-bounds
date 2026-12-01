const fs=require('fs'),path=require('path'),w=__dirname,src=require('./pencil.cjs'),A=src.algebra(10),B=src.algebra(9);
const perles='0000++++++++++++0++++++++++0--+----++++++++0-+0---+++0+++++++++++0++0--0+++++-++++++';
const pk=B.classify(B.decode(perles),false).key;
const rows=fs.readFileSync(path.join(w,'results.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
rows.push(JSON.parse(fs.readFileSync(path.join(w,'special-result.json'))));
const out=new Map(), fieldClasses=new Set();
for(const row of rows){
 if(!row.words)continue;
 for(const v of row.words){
  const m=A.decode(v.word),{key,g,group}=A.classify(m,true);
  if(v.degree===1)fieldClasses.add(key);
  if(out.has(key))continue;
  const perlesDeletions=[];
  for(let i=0;i<10;i++){
   const word=[...v.word].filter((_,j)=>!A.triples[j].includes(i)).join('');
   if(word.split('0').length!==perles.split('0').length)continue;
   if(B.classify(B.decode(word),false).key===pk)perlesDeletions.push(i);
  }
  const marks=new Set(Array.from({length:10},(_,i)=>Math.min(...group.map(a=>a.perm[i])))).size;
  const {F,orbits}=A.chambers(m,group);
  out.set(key,{shape:row.shape,word:v.word,key,root:v.root,degree:v.degree,perlesDeletions,g,marks,F,orbits});
 }
}

const all=[...out.values()].map(r=>({...r,rational:fieldClasses.has(r.key)}));
const universe=fs.readFileSync((process.argv[2]||path.join(w,'../abstract/classes.jsonl')),'utf8').trim().split('\n').map(JSON.parse);
const missing=all.filter(r=>!universe.some(q=>q.key===r.key));if(missing.length)throw Error('Missing abstract '+missing.length);
fs.writeFileSync(path.join(w,'all-real.jsonl'),all.map(x=>JSON.stringify(x)).join('\n')+'\n');
const no=universe.filter(r=>!out.has(r.key));fs.writeFileSync(path.join(w,'nonreal.jsonl'),no.map(x=>JSON.stringify(x)).join('\n')+'\n');
const stats={};for(const [what,a] of [['real',all],['rational',all.filter(r=>r.rational)],['irrational',all.filter(r=>!r.rational)],['newIrrational',all.filter(r=>!r.rational&&!r.perlesDeletions.length)],['overlapPerles',all.filter(r=>r.perlesDeletions.length)],['nonreal',no]]){
 stats[what]=[a.length,a.reduce((s,x)=>s+x.marks,0),a.reduce((s,x)=>s+x.orbits,0)];}
console.log(stats);fs.writeFileSync(path.join(w,'summary.json'),JSON.stringify(stats,null,2));
