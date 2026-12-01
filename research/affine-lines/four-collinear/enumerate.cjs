'use strict';
const fs=require('fs'),path=require('path'),dir=process.argv[2];
const {triples,decode}=require('./word.cjs');
const {enumerate,parseParent}=require('./extensions.cjs');
const {key}=require('./key.cjs');
const cases=new Map(),skip=99999;let all=0;
const stats={};
for(const name of ['positive','negative']){
    const words=fs.readFileSync(path.join(dir,name+'-parents.txt'),'ascii').trim().split(/\r?\n/);
    let parents=0,raw=0;const controls=[];
    for(const [id,word] of words.entries()){
        const z=word.indexOf('0');if(z<0||word.lastIndexOf('0')!==z)continue;
        if(parents===skip)break;parents++;
        const flat=triples[z],line=[...flat,9];parseParent(word);let n=0;
        enumerate(flat,s=>{
            if(s.split('0').length!==4)return;
            raw++;n++;const [k,m]=key(decode(word+s),line),old=cases.get(k);
            if(old&&old!==m)throw Error('Mark mismatch');
            cases.set(k,m);
        });
        controls.push(id+' '+n);
    }
    const pre=skip<27696?'sample-':'';
    fs.writeFileSync(path.join(dir,pre+name+'-repo.txt'),controls.join('\n')+'\n');
    stats[name]={parents,raw};all+=raw;
}
const items=[...cases.keys()].sort(),buf=Buffer.alloc(16*items.length);let marks=0;
for(const [i,k] of items.entries()){buf.write(k,i*16,15,'latin1');buf[i*16+15]=cases.get(k);marks+=cases.get(k);}
const pre=skip<27696?'sample-':'';
fs.writeFileSync(path.join(dir,pre+'abstract.bin'),buf);
stats.types=cases.size;stats.marks=marks;stats.raw=all;console.log(stats);
fs.writeFileSync(path.join(dir,pre+'abstract.json'),JSON.stringify(stats,null,2));
