'use strict';
const fs=require('node:fs'),path=require('node:path');
const [canonicalModule,seedSource,parentsFile,input,badOut,restOut,receiptOut]=process.argv.slice(2);
const {canonical,decode,frameData}=require(path.resolve(canonicalModule));
const seeds=new Map(fs.readFileSync(seedSource,'utf8').trimEnd().split(/\r?\n/).map(x=>{
    const r=JSON.parse(x);if(!r.direct)throw Error('Seed proof does not survive');
    return [r.key,r.marks];
}));
const parents=fs.readFileSync(parentsFile,'ascii').trimEnd().split(/\r?\n/);
const rows=fs.readFileSync(input),bad=fs.openSync(badOut,'w'),other=fs.openSync(restOut,'w');
if(rows.length%22)throw Error('Incomplete record');
const frames=new Map(),seen=new Set();let marked=0;
for(let off=0;off<rows.length;off+=22){
    const parent=parents[rows.readInt32LE(off)],z=rows.readBigUInt64LE(off+4),p=rows.readBigUInt64LE(off+12);
    let word=parent;
    for(let b=1n;b<(1n<<36n);b<<=1n)word+=(z&b)?'0':(p&b)?'+':'-';
    const mat=decode(word),pattern=parent.indexOf('0')+' '+z;
    let frame=frames.get(pattern);
    if(!frame){frame=frameData(mat);frames.set(pattern,frame);}
    const [bytes,marks]=canonical(mat,frame),key=bytes.toString('hex');
    if(marks!==rows[off+20])throw Error('Independent marking mismatch');
    const excluded=seeds.has(key);
    if(excluded){
        if(seen.has(key)||seeds.get(key)!==marks)throw Error('Inconsistent obstruction');
        seen.add(key);marked+=marks;
    }
    fs.writeSync(excluded?bad:other,rows,off,22);
}
fs.closeSync(bad);fs.closeSync(other);
fs.writeFileSync(receiptOut,JSON.stringify({classes:seen.size,marked,keys:[...seen].sort()})+'\n');
console.log(JSON.stringify({classes:seen.size,marked,remaining:rows.length/22-seen.size}));
