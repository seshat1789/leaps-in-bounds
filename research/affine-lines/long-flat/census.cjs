'use strict';
// Each input row is one labeled nine-element parent. Signs are in colex order.
const fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const {enumerate,parseParent,sign}=require('./extensions.cjs');
const {canonical,decode,frameData}=require('./canonical.cjs');
const {placements,normalize}=require('./placements.cjs');
const [parentFile,supplementFile,out,classesPath]=process.argv.slice(2);
const groups=new Map(),templates=new Map(),supplement=new Map();
function projective(word,size){
    if(size===9)return ['near-pencil',2];
    const chi=decode(word),pattern=word.replace(/[+-]/g,'1');
    let template=templates.get(pattern);
    if(!template){template=frameData(chi);templates.set(pattern,template);}
    const [key,markings]=canonical(chi,template);
    return [key.toString('base64'),markings];
}
for(const line of fs.readFileSync(supplementFile,'ascii').trim().split(/\r?\n/)){
    const row=JSON.parse(line),[key,marks]=projective(row.word,row.max);
    if(key!==row.key||supplement.has(key))throw Error('Supplement key mismatch');
    supplement.set(key,row.field);
}
let parents=0;
const jobs=Array(10).fill(0),extensions=Array(10).fill(0);
for(const line of fs.readFileSync(parentFile,'ascii').trimEnd().split(/\r?\n/)){
    const [word,...numbers]=line.trim().split(' ');
    const model=numbers.length?Array.from({length:9},(_,j)=>numbers.slice(j*3,j*3+3).map(BigInt)):null;
    parents++;parseParent(word);
    for(let b=1;b<9;b++)for(let a=0;a<b;a++){
        const flat=[];
        for(let q=0;q<9;q++)if(!sign(a,b,q))flat.push(q);
        if(flat.length<4||flat[0]!==a||flat[1]!==b)continue;
        const size=flat.length+1,placed=model?placements(model,flat):new Map();
        jobs[size]++;
        enumerate(flat,suffix=>{
            extensions[size]++;
            const [key,markings]=projective(word+suffix,size);
            let record=groups.get(key);
            if(!record){record={max:size,markings,source:false};groups.set(key,record);}
            if(record.markings!==markings)throw Error('Marking discrepancy');
            record.max=Math.max(size,record.max);
            if(!record.source&&placed.has(normalize(suffix)))record.source=true;
        });
    }
}
const census={},hash=crypto.createHash('sha256');let extra=0;
const classes=classesPath?fs.openSync(classesPath,'w'):null;
for(const key of [...groups.keys()].sort()){
    const item=groups.get(key);
    if(item.source&&supplement.has(key))throw Error('Redundant or conflicting supplement');
    const field=item.source?'rational':supplement.get(key);
    if(!field)throw Error('Unclassified type '+key);
    if(!item.source)extra++;
    const row=census[item.max]??=(Object.fromEntries(['rational','quadratic','nonreal'].map(k=>[k,[0,0]])));
    row[field][0]++;row[field][1]+=item.markings;
    const record=key+' '+item.max+' '+item.markings+' '+field+'\n';
    hash.update(record);
    if(classes!==null)fs.writeSync(classes,record);
}
if(classes!==null)fs.closeSync(classes);
if(extra!==supplement.size)throw Error('Supplement does not occur in the census');
fs.writeFileSync(out,JSON.stringify({parents,jobs,extensions,census,sortedClassesSha256:hash.digest('hex')},null,2)+'\n');
