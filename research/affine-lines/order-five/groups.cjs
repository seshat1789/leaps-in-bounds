'use strict';
const fs=require('fs'),path=require('path'),Module=require('module');
const file=path.resolve(__dirname,'./canonical.cjs');
const s=fs.readFileSync(file,'utf8').replace('let best=null','let autos=[],best=null').replace('best=buf.slice();','autos=[vertices.slice()];best=buf.slice();').replace('}else if(relation===0){','}else if(relation===0){const p=[];for(let j=0;j<10;j++)p[representative[j]]=order[j];autos.push(p);').replace('new Set(vertices.map(root)).size]','new Set(vertices.map(root)).size,autos]');
const mod=new Module(file);mod._compile(s,file);const {canonical,decode,frameData}=mod.exports;
const records=fs.readFileSync(path.join(__dirname,'five-words.jsonl'),'utf8').trim().split(/\r?\n/).map(x=>JSON.parse(x));
for(const r of records){
 const m=decode(r.word),[key,marks,autos]=canonical(m,frameData(m));
 if(key.toString('hex')!==r.key||marks!==r.markings||new Set(autos.map(a=>a.join(''))).size!==autos.length)throw Error('wrong canonical group');
 const profile={};
 for(const p of autos){
  const seen=new Set(),cycles=[];
  for(let i=0;i<10;i++)if(!seen.has(i)){let j=i,n=0;do{seen.add(j);n++;j=p[j];}while(j!==i);cycles.push(n)}
  const type=cycles.sort((a,b)=>a-b).join(',');profile[type]=(profile[type]||0)+1;
 }
 r.group_order=autos.length;r.order_five=profile['5,5']||0;r.cycles=profile;
 if(!r.order_five)throw Error('missing five action');
}
fs.writeFileSync(path.join(__dirname,'groups.jsonl'),records.map(x=>JSON.stringify(x)+'\n').join(''));
console.log(records.map(r=>[r.zeros,r.group_order,r.order_five]));

