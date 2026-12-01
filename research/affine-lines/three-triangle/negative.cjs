const fs=require('fs'),path=require('path'),{canon}=require('./key.cjs'),{decode,triples}=require('./canonical.cjs');
const dir=process.env.TRIANGLE_CACHE||__dirname; const {enumerate}=require('./minor/extensions.cjs');
const rows=fs.readFileSync(path.join(dir,'all-negative-nine.txt'),'utf8').trim().split(/\r?\n/);const negative=new Map();
for(let i=0;i<rows.length;i++){
 const w=rows[i];if(w.split('0').length>4)continue;
 for(const ext of enumerate(decode(w+'0'.repeat(36)))){
   const ch=w+ext;if(ch.split('0').length!==4)continue;
   const lines=triples.filter((_,k)=>ch[k]==='0');
   const a=canon(decode(ch),lines);if(a)negative.set(a[0],16*a[1]+a[2]);
 }
}
const dst=Buffer.alloc(negative.size*25);let j=0;
for(const [k,v] of [...negative].sort((a,b)=>a[0]<b[0]?-1:1)){dst.write(k,j,24,'latin1');dst[j+24]=v;j+=25;}
fs.writeFileSync(path.join(dir,'seed-negative.bin'),dst);console.log('seed forbidden',negative.size);
