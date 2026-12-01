'use strict';
const fs=require('node:fs'),path=require('node:path');
const [longFile,smallFile,orbitFile,pencilFile,dest]=process.argv.slice(2);
const {decode,classify,chambers}=require(path.resolve(pencilFile)).algebra(10);
const read=p=>fs.readFileSync(p,'utf8').trimEnd().split(/\r?\n/).filter(Boolean).map(JSON.parse);
const sym=new Map(read(orbitFile).map(r=>[r.key,r]));
if(sym.size!==53999)throw Error('Missing symmetric class controls');
const small=JSON.parse(fs.readFileSync(smallFile)),seen=new Set();
const long={rational:[0,0,0],irrational:[0,0,0],nonreal:[0,0,0]};
for(const r of read(longFile)){
    const a=decode(r.word),c=classify(a,true),orbit=chambers(a,c.group);
    if(seen.has(c.key))throw Error('Repeated signed class');seen.add(c.key);
    const faces=46-r.sizes.reduce((sum,m)=>sum+(m-1)*(m-2)/2,0);
    if(orbit.F!==faces||r.weight!==r.sizes.reduce((sum,m)=>sum+m-2,0))throw Error('Incidence mismatch');
    let remaining=new Set(Array.from({length:10},(_,i)=>i)),marks=0;
    while(remaining.size){
        const x=remaining.values().next().value;
        for(const element of c.group)remaining.delete(element.perm[x]);
        marks++;
    }
    if(marks!==r.marks)throw Error('Marking mismatch');
    const other=sym.get(c.key);
    if(c.group.length===1 ? (other||orbit.orbits!==faces) :
        (!other||other.g!==c.group.length||other.F!==faces||other.orbits!==orbit.orbits))
        throw Error('Independent chamber census mismatch');
    const t=long[r.field==='quadratic'?'irrational':r.field];
    t[0]++;t[1]+=marks;t[2]+=orbit.orbits;
}
const all={};
for(const field of Object.keys(long))all[field]=small[field].map((n,i)=>n+long[field][i]);
const result={columns:['projective','horizon_orbits','point_order_types'],long,all};
fs.writeFileSync(dest,JSON.stringify(result,null,2)+'\n');
console.log(result);
