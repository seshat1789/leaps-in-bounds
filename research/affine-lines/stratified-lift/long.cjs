'use strict';
const fs=require('fs'),path=require('path'),Module=require('module');
const canonicalPath=path.resolve(process.argv[2]);
const source=fs.readFileSync(canonicalPath,'utf8');
const edited=source.replace('let best=null','let equalOrders=0,best=null').replace('best=buf.slice();','equalOrders=1;best=buf.slice();').replace('}else if(relation===0){','}else if(relation===0){equalOrders++;').replace('new Set(vertices.map(root)).size]','new Set(vertices.map(root)).size,equalOrders]');
const m=new Module(canonicalPath);m._compile(edited,canonicalPath);
const {canonical,decode,frameData}=m.exports;
const digits=Array.from({length:243},(_,i)=>i.toString(3).padStart(5,'0').replace(/[012]/g,d=>'-0+'[d]));
const dsu=new Map(),templates=new Map();
for(const row of fs.readFileSync(path.resolve(process.argv[3]),'utf8').trim().split(/\r?\n/)){
 const [key,size,marks,field]=row.split(' ');if(field==='nonreal') continue;
 let order=1,word;
 if(key==='near-pencil'){word='0'.repeat(84)+'+'.repeat(36);order=18;}
 else{
  word=Array.from(Buffer.from(key,'base64'),i=>digits[i]).join('');
  if(+marks!==10){
   const chi=decode(word),mask=word.replace(/[+-]/g,'1');
   let template=templates.get(mask);if(!template){template=frameData(chi);templates.set(mask,template);}
   const [b,n,g]=canonical(chi,template);
   if(b.toString('base64')!==key||n!==+marks)throw Error(key);order=g;
  }
 }
 const tag=word.replace(/[+-]/g,'1')+' '+order;
 dsu.set(tag,(dsu.get(tag)||0)+1);
}
fs.writeFileSync(process.argv[4],Array.from(dsu,([k,v])=>k+' '+v).join('\n')+'\n');

