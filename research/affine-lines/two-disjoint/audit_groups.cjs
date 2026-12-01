'use strict';
const fs=require('fs');
const {decode,triples}=require('./word.cjs');
const {canonical}=require('./key.cjs');
const records=fs.readFileSync(process.argv[2]);
if(records.length%17)throw Error('Truncated key');
const histogram=new Map();let totalMarkings=0;
for(let j=0;j<records.length;j+=17){
    const b=records.subarray(j,j+17);totalMarkings+=b[16];
    let order=1;
    if(b[16]!==10){
        const word=Array.from({length:120},(_,i)=>i===0||i===b[0]?'0':b[1+(i>>3)]&(128>>(i&7))?'+':'-').join('');
        const [key,mark,size]=canonical(decode(word),[triples[0],triples[b[0]]]);
        if(Buffer.from(key,'latin1').compare(b.subarray(0,16))||mark!==b[16]||size<2)throw Error('Symmetry mismatch');
        order=size;
    }
    histogram.set(order,(histogram.get(order)??0)+1);
}
console.log(JSON.stringify({orders:Object.fromEntries(histogram),totalMarkings}));
