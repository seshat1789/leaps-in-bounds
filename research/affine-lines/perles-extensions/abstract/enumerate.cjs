const fs=require('fs'),path=require('path'),w=__dirname;
const E=require('./extensions.cjs'),A=require('./pencil.cjs').algebra(10);
const parent='0000++++++++++++0++++++++++0--+----++++++++0-+0---+++0+++++++++++0++0--0+++++-++++++';
E.parseParent(parent);
const cases=new Map(),output=[];E.enumerate(s=>{
 const word=parent+s,arr=A.decode(word),{key,g,group}=A.classify(arr,true);
 if(!cases.has(key)){
  const marks=new Set(Array.from({length:10},(_,i)=>Math.min(...group.map(a=>a.perm[i])))).size;
  const {F,orbits}=A.chambers(arr,group);cases.set(key,{key,word,g,marks,F,orbits});
 }
 output.push([s,key]);
});
fs.writeFileSync(path.join(w,'extensions.tsv'),output.map(a=>a.join('\t')).join('\n')+'\n');
fs.writeFileSync(path.join(w,'types.jsonl'),[...cases.values()].map(a=>JSON.stringify(a)).join('\n')+'\n');
console.log(output.length,cases.size,[...cases.values()].reduce((s,r)=>s+r.marks,0),[...cases.values()].reduce((s,r)=>s+r.orbits,0));
