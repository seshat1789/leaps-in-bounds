'use strict';
const fs=require('fs'),path=require('path'),dir=process.argv[2];
const {key}=require('./key.cjs'),{decode}=require('./word.cjs');
const bad=fs.readFileSync(path.join(dir,'forbidden.bin')),excluded=new Set();
for(let i=0;i<bad.length;i+=16)excluded.add(bad.subarray(i,i+16).toString('latin1'));
const data=fs.readFileSync(path.join(dir,'abstract.bin')),distribution={rational:{},nonreal:{}};
for(let i=0;i<data.length;i+=16){
    let s='';for(let j=0;j<120;j++)s+=j<4?'0':(data[i+(j>>3)]&(128>>(j&7)))?'+':'-';
    const [k,m,g]=key(decode(s),[0,1,2,3]);if(data[i+15]!==m||data.subarray(i,i+15).toString('latin1')!==k)throw Error('class mismatch');
    const hist=excluded.has(data.subarray(i,i+16).toString('latin1'))?distribution.nonreal:distribution.rational;
    hist[g]=(hist[g]||0)+1;
}
fs.writeFileSync(path.join(dir,'orders.json'),JSON.stringify(distribution,null,2));console.log(distribution);
