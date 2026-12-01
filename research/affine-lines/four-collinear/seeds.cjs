'use strict';
const fs=require('fs'),path=require('path'),dir=process.argv[2];
const {triples,decode}=require('./word.cjs'),{key}=require('./key.cjs');
const labels=[0,1,2,3,4,5,6,7,8,9],lines=[];
for(let d=3;d<10;d++)for(let c=2;c<d;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)lines.push([a,b,c,d]);
const seeds=fs.readFileSync(path.join(dir,'seeds.txt'),'ascii').trim().split(/\r?\n/);
const rules=JSON.parse(fs.readFileSync(path.join(dir,'strict.json'),'ascii'));
const selected=new Map(),unproved=new Set();let tested=0,surviving=0;
for(const [id,word] of seeds.entries()){
    const chi=decode(word),at=(p,a,b)=>chi[100*p+10*a+b],rule=rules[id];
    for(const line of lines){
        const others=labels.filter(q=>!line.includes(q));let valid=true;
        for(const p of line){
            const inside=line.filter(z=>z!==p);
            for(let j=1;j<3&&valid;j++)for(let i=0;i<j;i++)for(let k=1;k<6&&valid;k++)for(let l=0;l<k;l++){
                const a=inside[i],b=inside[j],c=others[l],d=others[k];
                if(at(p,a,c)*at(p,b,d)!==at(p,a,d)*at(p,b,c)){valid=false;break;}
            }
        }
        if(!valid)continue;tested++;
        const zs=triples.flatMap((t,j)=>t.every(p=>line.includes(p))?[j]:[]),ss=word.split('');
        for(const j of zs)ss[j]='0';
        const [k,m]=key(decode(ss.join('')),line);
        if(zs.some(z=>rule.required.includes(z))||!rule.strict.some(t=>zs.every(z=>!t.includes(z)))){
            unproved.add(k);continue;
        }
        surviving++;selected.set(k,m);
    }
}
const data=Buffer.alloc(selected.size*16);let i=0,marks=0;
for(const k of [...selected.keys()].sort()){data.write(k,i,15,'latin1');data[i+15]=selected.get(k);marks+=selected.get(k);i+=16;}
fs.writeFileSync(path.join(dir,'forbidden.bin'),data);const receipt={tested,surviving,classes:selected.size,marks,unprovedOnly:[...unproved].filter(k=>!selected.has(k)).length};fs.writeFileSync(path.join(dir,'seed-receipt.json'),JSON.stringify(receipt));console.log(receipt);
