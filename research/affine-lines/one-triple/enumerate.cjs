'use strict';
const fs=require('fs'),path=require('path');
const {canonical}=require('./key.cjs'),{decode}=require('./word.cjs');
const {enumerate,parseParent}=require('./extensions.cjs');
const [words,dir]=process.argv.slice(2);
const input=fs.readFileSync(words,'ascii').trim().split(/\r?\n/);
fs.mkdirSync(dir,{recursive:true});
for(let start=0;start<input.length;start+=64){
    const prefix=path.join(dir,String(start).padStart(4,'0'));
    const chunk=input.slice(start,start+64),cases=new Map();
    let raw=0;
    for(const word of chunk){
        parseParent(word);
        for(let b=1;b<9;b++)for(let a=0;a<b;a++){
            enumerate([a,b],suffix=>{
                if(suffix.indexOf('0')!==suffix.lastIndexOf('0'))return;
                raw++;
                const [key,markings]=canonical(decode(word+suffix),[a,b,9]);
                if(cases.has(key)&&cases.get(key)!==markings)throw Error('Orbit mismatch');
                cases.set(key,markings);
            });
        }
    }
    const buf=Buffer.alloc(cases.size*16);let j=0;
    for(const [key,m] of cases){buf.write(key,j,15,'latin1');buf[j+15]=m;j+=16;}
    fs.writeFileSync(prefix+'.bin',buf);
    fs.writeFileSync(prefix+'.json',JSON.stringify({parents:chunk.length,raw,classes:cases.size}));
}
