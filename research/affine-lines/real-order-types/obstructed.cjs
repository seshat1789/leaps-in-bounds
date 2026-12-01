'use strict';
const fs=require('node:fs'),path=require('node:path');
const [pencilModule,uniformFile,source,format,destination]=process.argv.slice(2);
const {decode,classify,chambers,triples}=require(path.resolve(pencilModule)).algebra(10);
const data=fs.readFileSync(source),seen=new Set(),uniformKeys=new Set();
const summaries={uniform:{classes:0,markings:0,order_types:0,symmetric:0},nonuniform:{classes:0,markings:0,order_types:0,symmetric:0}};
const decoded=Array.from({length:243},(_,i)=>i.toString(3).padStart(5,'0').replace(/[012]/g,d=>'-0+'[d]));
function marked(group){
    const root=Array.from({length:10},(_,i)=>i),get=i=>{while(root[i]!==i)i=root[i];return i;};
    for(const a of group)for(let i=0;i<10;i++)root[get(i)]=get(a.perm[i]);
    return new Set(root.map(get)).size;
}
function faces(word){
    const lines=new Map();
    for(let i=0;i<120;i++)if(word[i]==='0'){
        const [a,b,c]=triples[i],m=1<<a|1<<b|1<<c;
        for(const [u,v] of [[a,b],[a,c],[b,c]])lines.set(10*u+v,(lines.get(10*u+v)||0)|m);
    }
    let f=46;
    for(const m of new Set(lines.values())){
        let count=0;for(let i=0;i<10;i++)count+=m>>i&1;
        f-=(count-1)*(count-2)/2;
    }
    return f;
}
function add(word,m,category){
    const r=summaries[category];let f=faces(word);
    if(m<10){
        const arr=decode(word),{key,group}=classify(arr,true);
        if(category==='uniform'){
            if(uniformKeys.has(key))throw Error('Duplicate uniform class');
            uniformKeys.add(key);m=marked(group);
        }else if(marked(group)!==m){throw Error('Input marking mismatch');}
        if(group.length>1){
            if(seen.has(key))throw Error('Duplicate symmetric class');seen.add(key);r.symmetric++;
            const orb=chambers(arr,group);
            if(orb.F!==f)throw Error('Flat/chamber discrepancy');
            f=orb.orbits;
        }
    }
    r.classes++;r.markings+=m;r.order_types+=f;
}
for(const w of fs.readFileSync(uniformFile,'ascii').trimEnd().split(/\r?\n/))add(w,0,'uniform');
if(format==='binary'){
    if(data.length%26)throw Error('Incomplete packed signed word stream');
    for(let i=0;i<data.length;i+=26){
        let word='';for(let j=0;j<24;j++)word+=decoded[data[i+j]];
        add(word,data[i+24],'nonuniform');
    }
}else if(format==='text'){
    for(const line of data.toString('ascii').trimEnd().split(/\r?\n/)){
        const [word,m]=line.split(' ');if(word.length!==120)throw Error('Bad signed word');
        add(word,Number(m),'nonuniform');
    }
}else throw Error('Expected text or binary');
if(summaries.uniform.classes!==242||summaries.uniform.markings!==2319||summaries.uniform.order_types!==10635||
    summaries.nonuniform.classes!==420713||summaries.nonuniform.markings!==4203429)throw Error('Obstruction family mismatch');
const upper=3941113122-summaries.uniform.order_types-summaries.nonuniform.order_types;
const receipt={...summaries,upper,symmetric_keys:[...seen].sort()};
fs.writeFileSync(destination,JSON.stringify(receipt)+'\n');
console.log({summaries,upper,symmetric:seen.size});
