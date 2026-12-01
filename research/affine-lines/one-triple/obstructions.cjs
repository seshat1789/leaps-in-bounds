'use strict';
// For a uniform seed, zero one bracket. Three-term GP only changes for a pivot
// in the triple and two further labels outside it. Both surviving terms must
// have opposite signs in every such relation.
const fs=require('fs'),path=require('path');
const {canonical}=require('./key.cjs');
const {decode,triples}=require('./word.cjs');
const labels=Array.from({length:10},(_,i)=>i);
const seeds=fs.readFileSync(process.argv[2],'ascii').trim().split(/\r?\n/);
const found=new Map();let total=0;
for(const [id,seed] of seeds.entries()){
    const chi=decode(seed),at=(a,b,c)=>chi[100*a+10*b+c];
    for(const [which,triple] of triples.entries()){
        const complement=labels.filter(q=>!triple.includes(q));
        let valid=true;
        for(const p of triple){
            const [a,b]=triple.filter(i=>i!==p);
            for(let j=1;j<7&&valid;j++)for(let i=0;i<j;i++){
                const c=complement[i],d=complement[j];
                if(at(p,a,c)*at(p,b,d)!==at(p,a,d)*at(p,b,c)){valid=false;break;}
            }
        }
        if(!valid)continue;
        total++;
        const word=seed.slice(0,which)+'0'+seed.slice(which+1);
        const [key,markings]=canonical(decode(word),triple);
        if(found.has(key)&&found.get(key).markings!==markings)throw Error('Mark mismatch');
        found.set(key,{id,which,markings});
    }
}

const keys=[...found.keys()].sort(),buf=Buffer.alloc(keys.length*16);
for(const [i,key] of keys.entries()){
    buf.write(key,i*16,15,'latin1');buf[i*16+15]=found.get(key).markings;
}
if(total!==3206||keys.length!==2452)throw Error('Unexpected nonrealizable seed specializations');
fs.writeFileSync(process.argv[3],buf);
