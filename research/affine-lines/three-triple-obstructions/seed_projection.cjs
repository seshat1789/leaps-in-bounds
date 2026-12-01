'use strict';
const fs=require('node:fs'),path=require('node:path');
const [core,seedFile,ruleFile,output]=process.argv.slice(2);
const {decode,triples,frameData,canonical}=require(path.resolve(core));
const seeds=fs.readFileSync(seedFile,'ascii').trimEnd().split(/\r?\n/);
const checks=JSON.parse(fs.readFileSync(ruleFile,'ascii')),V=[0,1,2,3,4,5,6,7,8,9];
const masks=triples.map(t=>t.reduce((m,p)=>m|1<<p,0));
const byCategory=new Map(),templates=new Map();
for(let id=0;id<seeds.length;id++){
    const word=seeds[id],chi=decode(word),at=(p,a,b)=>chi[100*p+10*a+b],eligible=[];
    for(let i=0;i<120;i++){
        const t=triples[i],rest=V.filter(x=>!t.includes(x));let ok=true;
        for(const p of t){
            const [a,b]=t.filter(x=>x!==p);
            for(let u=0;u<7&&ok;u++)for(let v=0;v<u;v++)
                if(at(p,a,rest[u])*at(p,b,rest[v])!==at(p,a,rest[v])*at(p,b,rest[u])){ok=false;break;}
        }
        if(ok)eligible.push(i);
    }
    for(let a=0;a<eligible.length;a++)for(let b=0;b<a;b++)for(let c=0;c<b;c++){
        const ids=[eligible[c],eligible[b],eligible[a]],t=ids.map(i=>masks[i]);
        const intersections=[t[0]&t[1],t[1]&t[2],t[2]&t[0]];
        if(intersections.some(x=>x&(x-1)))continue;
        const n=intersections.filter(Boolean).length;
        const label=n===0?'disjoint':n===1?'mixed':n===2?'path':(t[0]&t[1]&t[2])?'star':'triangle';
        const rule=checks[id];
        const direct=ids.every(i=>!rule.required.includes(i)) && rule.strict.some(pair=>pair.every(i=>!ids.includes(i)));
        const chars=word.split('');for(const i of ids)chars[i]='0';
        const signed=chars.join(''),mat=decode(signed),pattern=ids.join(',');
        let frame=templates.get(pattern);
        if(!frame){frame=frameData(mat);templates.set(pattern,frame);}
        const [bytes,marks]=canonical(mat,frame),key=bytes.toString('hex');
        if(!byCategory.has(label))byCategory.set(label,{seen:new Map(),tested:0,direct:0});
        const row=byCategory.get(label);row.tested++;row.direct+=+direct;
        if(!row.seen.has(key))row.seen.set(key,{key,marks,id,zeros:ids,direct,word:signed});
        else if(row.seen.get(key).marks!==marks)throw Error('Marking discrepancy');
    }
}
fs.mkdirSync(output,{recursive:true});
for(const [label,{seen,tested,direct}] of byCategory){
    const records=Array.from(seen.values()).sort((a,b)=>a.key<b.key?-1:1);
    fs.writeFileSync(path.join(output,label+'.jsonl'),records.map(r=>JSON.stringify(r)+'\n').join(''));
    console.log(JSON.stringify({label,tested,direct,classes:records.length,marks:records.reduce((n,r)=>n+r.marks,0)}));
}
