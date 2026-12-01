'use strict';
const fs=require('node:fs'),path=require('node:path');
const [extensions,frames,parentFile,outFile,rawFile]=process.argv.slice(2);
const {decode,canonical,frameData}=require(path.resolve(frames));
const {enumerate,parseParent}=require(path.resolve(extensions));
const seen=new Map(),rows=[];
for(const line of fs.readFileSync(parentFile,'ascii').trim().split(/\r?\n/).filter(Boolean)){
    const [id,A,B,word]=line.split(' ');
    const common=Array.from(A).some(a=>B.includes(a))?1:0;
    parseParent(word);let count=0,template;
    enumerate(s=>{
        const signed=word+s,mat=decode(signed);
        if(!template)template=frameData(mat);
        const [bytes,marks]=canonical(mat,template),key=bytes.toString('hex');
        const old=seen.get(key);
        if(old && (old[0]!==marks||old[1]!==common))throw Error('Mark inconsistency');
        seen.set(key,[marks,common]);count++;
    });
    rows.push([id,common,count].join(' '));
}
const stream=fs.openSync(outFile,'w'),totals=[[0,0],[0,0]];
for(const [key,[marks,common]] of [...seen].sort(([x],[y])=>x<y?-1:x>y?1:0)){
    fs.writeSync(stream,Buffer.concat([Buffer.from(key,'hex'),Buffer.from([marks,common])]));
    totals[common][0]++;totals[common][1]+=marks;
}
fs.closeSync(stream);
fs.writeFileSync(rawFile,rows.join('\n')+'\n');
console.log(JSON.stringify({parents:rows.length,classes:seen.size,totals}));
