'use strict';
const fs=require('fs'),path=require('path');
const {canonical}=require('./key.cjs'),{decode,triples}=require('./word.cjs');
const {enumerate,parseParent}=require('./extensions.cjs');
const [words,dir]=process.argv.slice(2);
const input=fs.readFileSync(words,'ascii').trim().split(/\r?\n/);
fs.mkdirSync(dir,{recursive:true});
for(let start=0;start<input.length;start+=64){
    const prefix=path.join(dir,String(start).padStart(4,'0'));
    const chunk=input.slice(start,start+64),cases=new Map();
    if(fs.existsSync(prefix+'.json')){
        const old=JSON.parse(fs.readFileSync(prefix+'.json','utf8'));
        if(old.parents!==chunk.length || fs.statSync(prefix+'.bin').size!==17*old.classes)
            throw Error('Incomplete census checkpoint '+prefix);
        continue;
    }
    let raw=0;
    for(const word of chunk){
        const line=triples[word.indexOf('0')];parseParent(word);
        for(let b=1;b<9;b++)for(let a=0;a<b;a++){
            if(line.includes(a)||line.includes(b))continue; enumerate([a,b],suffix=>{
                if(suffix.indexOf('0')!==suffix.lastIndexOf('0'))return;
                raw++;
                const [key,markings]=canonical(decode(word+suffix),[line,[a,b,9]]);
                if(cases.has(key)&&cases.get(key)!==markings)throw Error('Orbit mismatch');
                cases.set(key,markings);
            });
        }
    }
    const buf=Buffer.alloc(cases.size*17);let j=0;
    for(const [key,m] of cases){buf.write(key,j,16,'latin1');buf[j+16]=m;j+=17;}
    fs.writeFileSync(prefix+'.bin',buf);
    fs.writeFileSync(prefix+'.json.tmp',JSON.stringify({parents:chunk.length,raw,classes:cases.size}));
    fs.renameSync(prefix+'.json.tmp',prefix+'.json');
}
