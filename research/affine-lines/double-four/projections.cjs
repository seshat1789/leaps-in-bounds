'use strict';
const fs=require('node:fs'),path=require('node:path');
const [frames,seedsPath,rulesPath,outPath]=process.argv.slice(2);
const {decode,frameData,canonical,triples}=require(path.resolve(frames));
const rules=JSON.parse(fs.readFileSync(rulesPath));
const all=fs.readFileSync(seedsPath,'ascii').trimEnd().split(/\r?\n/);
const labels=Array.from({length:10},(_,i)=>i),flats=[];
for(let d=3;d<10;d++)for(let c=2;c<d;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++){
    const line=[a,b,c,d];
    flats.push({line, mask:line.reduce((m,p)=>m|1<<p,0),indices:triples.map((t,i)=>t.every(p=>line.includes(p))?i:-1).filter(i=>i>=0)});
}
const result=new Map();let tested=0,survived=0;
for(const [id,word] of all.entries()){
    const chi=decode(word), at=(i,j,k)=>chi[100*i+10*j+k];
    const rings=labels.map(i=>{
        const tail=labels.filter(j=>i!==j),anchor=tail.shift();
        return [anchor,...tail.sort((a,b)=>-at(i,anchor,a)*at(i,anchor,b)*at(i,a,b))];
    });
    const eligible=flats.filter(({line,mask})=>line.every(i=>{
        const ring=rings[i];let jumps=0;
        for(let j=0;j<9;j++)if(((mask>>ring[j])^(mask>>ring[(j+1)%9]))&1)jumps++;
        return jumps===2;
    }));
    for(let i=1;i<eligible.length;i++)for(let j=0;j<i;j++){
        const a=eligible[i],b=eligible[j],shared=a.mask&b.mask;
        if(shared&(shared-1))continue;
        const zeros=[...a.indices,...b.indices],rule=rules[id];
        const proof=zeros.every(z=>!rule.required.includes(z))&&rule.strict.some(pair=>pair.every(z=>!zeros.includes(z)));
        const chars=[...word];for(const z of zeros)chars[z]='0';
        const signed=chars.join(''),mat=decode(signed),[bytes,marks]=canonical(mat,frameData(mat)),key=bytes.toString('hex');
        if(!result.has(key)||proof)result.set(key,{key,marks,common:shared?1:0,id,zeros,proof});
        tested++;survived+=+proof;
    }
}
const rows=[...result.values()];
fs.writeFileSync(outPath,JSON.stringify(rows,null,2)+'\n');
console.log({tested,survived,classes:rows.length,direct:rows.filter(r=>r.proof).length,marks:rows.reduce((n,r)=>n+r.marks,0)});
