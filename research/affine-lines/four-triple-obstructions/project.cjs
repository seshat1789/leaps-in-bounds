'use strict';
const fs=require('node:fs'),path=require('node:path');
const [core,seedFile,rulesFile,shapesFile,output]=process.argv.slice(2);
const {decode,triples,frameData,canonical}=require(path.resolve(core)),vertices=Array.from({length:10},(_,i)=>i);
const seeds=fs.readFileSync(seedFile,'ascii').trimEnd().split(/\r?\n/),rules=JSON.parse(fs.readFileSync(rulesFile,'utf8'));
const shapes=JSON.parse(fs.readFileSync(shapesFile,'utf8')),byOrder=new Map();
function perms(arr){return arr.length?arr.flatMap((x,i)=>perms(arr.filter((_,j)=>i!==j)).map(p=>[x,...p])):[[]];}
for(const shape of shapes)for(const p of perms([0,1,2,3])){
    const masks=vertices.map(v=>p.reduce((m,l,j)=>m|(shape.lines[l].includes(v)?1<<j:0),0));
    const key=masks.sort((a,b)=>a-b).map(m=>m.toString(16)).join('');
    if(byOrder.has(key)&&byOrder.get(key)!==shape.id)throw Error('Mixed shape keys');
    byOrder.set(key,shape.id);
}
const bitMasks=triples.map(t=>t.reduce((m,v)=>m|1<<v,0)),patterns=new Map(),types=new Map();
for(const s of shapes)types.set(s.id,{seen:new Map(),tested:0,direct:0});
for(const [id,word] of seeds.entries()){
    const chi=decode(word), at=(p,a,b)=>chi[100*p+10*a+b],eligible=[];
    for(let i=0;i<120;i++){
        const t=triples[i],outer=vertices.filter(v=>!t.includes(v));let ok=true;
        for(const p of t){
            const [a,b]=t.filter(v=>v!==p);
            for(let u=0;u<7&&ok;u++)for(let v=0;v<u;v++){
                if(at(p,a,outer[u])*at(p,b,outer[v])!==at(p,a,outer[v])*at(p,b,outer[u])){ok=false;break;}
            }
        }
        if(ok)eligible.push(i);
    }
    const rule=rules[id];
    function choose(ids,next){
        if(ids.length<4){
            for(let j=next;j<eligible.length;j++){
                const i=eligible[j];
                if(ids.some(k=>{const s=bitMasks[i]&bitMasks[k];return !!(s&(s-1));}))continue;
                choose([...ids,i],j+1);
            }
            return;
        }
        const template=ids.join(',');
        const chars=[...word];for(const k of ids)chars[k]='0';
        const signed=chars.join(''),mat=decode(signed);
        let data=patterns.get(template);
        if(!data){
            const key=vertices.map(v=>ids.reduce((m,k,j)=>m|((bitMasks[k]>>v&1)<<j),0)).sort((a,b)=>a-b).map(m=>m.toString(16)).join('');
            if(!byOrder.has(key))throw Error('Unknown linear hypergraph');
            data={shape:byOrder.get(key),frame:frameData(mat)};
            patterns.set(template,data);
        }
        const direct=ids.every(i=>!rule.required.includes(i))&&rule.strict.some(t=>t.every(i=>!ids.includes(i)));
        const [bytes,marks]=canonical(mat,data.frame),key=bytes.toString('hex'),row=types.get(data.shape);
        row.tested++;row.direct+=+direct;
        const old=row.seen.get(key);
        if(old&&old.marks!==marks)throw Error('Mark mismatch');
        if(!old||(!old.direct&&direct))row.seen.set(key,{key,marks,id,zeros:ids,direct,word:signed});
    }
    choose([],0);
}
fs.mkdirSync(output,{recursive:true});
const summary={};
for(const [shape,row] of types){
    const result=[...row.seen.values()].sort((a,b)=>a.key.localeCompare(b.key,'en'));
    fs.writeFileSync(path.join(output,shape+'.jsonl'),result.map(r=>JSON.stringify(r)+'\n').join(''));
    summary[shape]={occurrences:row.tested,surviving:row.direct,classes:result.length,marks:result.reduce((a,r)=>a+r.marks,0),direct_classes:result.filter(r=>r.direct).length};
}
fs.writeFileSync(path.join(output,'reference.json'),JSON.stringify(summary,null,2)+'\n');
console.log(JSON.stringify(summary));
