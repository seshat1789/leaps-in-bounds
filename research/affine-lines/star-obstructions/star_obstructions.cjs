'use strict';
const fs=require('fs'),path=require('path');
const {canonical:uniform,tensor,triples:t9}=require('./uniform9.cjs');

const {decode,triples,frameData,canonical:independent}=require('./frame.cjs');
const [parentFile,seedFile,outDir,ruleFile]=process.argv.slice(2);
const rules=JSON.parse(fs.readFileSync(ruleFile,'ascii'));
fs.mkdirSync(outDir,{recursive:true});
const local=name=>path.join(outDir,name);
const catalogue=new Map(),lookup=new Map();
const parentRows=fs.readFileSync(parentFile,'ascii').trim().split(/\r?\n/);
if(parentRows.length!==4382)throw Error('Use all 4,381 FMM positive uniform parents followed by its one negative parent');
for(const [i,word] of parentRows.entries()){
    if(word.includes('0'))throw Error('Expected a uniform input');
    const obj=uniform(word);
    if(catalogue.has(obj.key))throw Error('Uniform catalog collision');
    const name=i===4381?'negative':'positive',id=i===4381?0:i;
    catalogue.set(obj.key,{...obj,name,id,word});
}
if(catalogue.size!==4382)throw Error('Uniform catalog incomplete');
function mapsFor(chi,common){
    const labels=Array.from({length:10},(_,i)=>i).filter(i=>i!==common);
    const word=t9.map(([a,b,c])=>'0+-'.at(chi[100*labels[a]+10*labels[b]+labels[c]])).join('');
    if(!lookup.has(word)){
        const d=uniform(word),parent=catalogue.get(d.key);
        const d0=d.orders[0],maps=[];
        for(const f of parent.orders){
            const inverse=[],g=[];
            for(let j=0;j<9;j++){inverse[f.p[j]]=d0.p[j];g[f.p[j]]=d0.g[d0.p[j]]*f.g[f.p[j]];}
            let n=0;
            for(const [a,b,c] of t9){
                const v=chi[100*labels[inverse[a]]+10*labels[inverse[b]]+labels[inverse[c]]]*g[a]*g[b]*g[c];
                if('0+-'.at(v)!==parent.word[n++])throw Error('Transport changed a parent bracket');
            }
            maps.push({inverse,g});
        }
        lookup.set(word,{name:parent.name,id:parent.id,maps});
    }
    return {labels,...lookup.get(word)};
}
const pairMask=(1n<<36n)-1n;
function sharedKey(chi,common,marks){
    const {name,id,labels,maps}=mapsFor(chi,common);
    let zmin=null,pmin,stabilizer=0;
    for(const {inverse,g} of maps){
        let z=0n,p=0n,bit=1n;
        for(let b=1;b<9;b++)for(let a=0;a<b;a++,bit<<=1n){
            const v=chi[100*labels[inverse[a]]+10*labels[inverse[b]]+common]*g[a]*g[b];
            if(!v)z|=bit;else if(v>0)p|=bit;
        }
        const rev=pairMask^z^p;if(rev<p)p=rev;
        if(zmin===null||z<zmin||(z===zmin&&p<pmin)){zmin=z;pmin=p;stabilizer=1;}
        else if(z===zmin&&p===pmin)stabilizer++;
    }
    const buf=Buffer.alloc(22);buf.writeInt32LE(id);buf.writeBigUInt64LE(zmin,4);buf.writeBigUInt64LE(pmin,12);
    buf[20]=marks;buf[21]=stabilizer;
    return {name,buf};
}
const seeds=fs.readFileSync(seedFile,'ascii').trim().split(/\r?\n/);
const labels=Array.from({length:10},(_,i)=>i),byGroup=new Map(),forward=new Map(),outputs={};
const tested={3:0,4:0},surviving={3:0,4:0};
for(const [id,seed] of seeds.entries()){
    const chi=decode(seed),at=(a,b,c)=>chi[100*a+10*b+c],eligible=[];
    for(const [j,t] of triples.entries()){
        const outside=labels.filter(v=>!t.includes(v));let valid=true;
        for(const p of t){
            const [a,b]=t.filter(i=>i!==p);
            for(let l=1;l<7&&valid;l++)for(let k=0;k<l;k++){
                const c=outside[k],d=outside[l];
                if(at(p,a,c)*at(p,b,d)!==at(p,a,d)*at(p,b,c)){valid=false;break;}
            }
        }
        if(valid)eligible.push(j);
    }

    for(const pivot of labels){
        const incident=eligible.filter(j=>triples[j].includes(pivot));
        function visit(start,used,selected){
            if(selected.length>=3){
                const k=selected.length,rule=rules[id];
                tested[k]++;
                if(selected.every(j=>!rule.required.includes(j))&&rule.strict.some(t=>selected.every(j=>!t.includes(j))))surviving[k]++;
                const chars=seed.split('');for(const j of selected)chars[j]='0';
                const word=chars.join(''),mat=decode(word);
                const [standard,m]=independent(mat,frameData(mat)),ref=standard.toString('hex');
                const {name,buf}=sharedKey(mat,pivot,m),label='star'+k+'-'+name;
                const key=buf.toString('hex'),identity=label+key;
                if(byGroup.has(ref)&&byGroup.get(ref)!==identity)throw Error('Class split');
                if(forward.has(identity)&&forward.get(identity)!==ref)throw Error('Class merged');
                byGroup.set(ref,identity);forward.set(identity,ref);
                const map=outputs[label]??=new Map();
                if(!map.has(key))map.set(key,{buf,m,ref,id,selected:[...selected],word});
            }
            if(selected.length===4)return;
            for(let i=start;i<incident.length;i++){
                const j=incident[i],ends=triples[j].filter(p=>p!==pivot);
                const mask=(1<<ends[0])|(1<<ends[1]);if(used&mask)continue;
                selected.push(j);visit(i+1,used|mask,selected);selected.pop();
            }
        }
        visit(0,0,[]);
    }
}
const stats={tested,surviving,classes:byGroup.size};
for(const [name,map] of Object.entries(outputs)){
    const cases=[...map.values()].sort((a,b)=>Buffer.compare(a.buf,b.buf));
    fs.writeFileSync(local(name+'.bin'),Buffer.concat(cases.map(r=>r.buf)));

    fs.writeFileSync(local(name+'.jsonl'),cases.map(({buf,m,ref,id,selected,word})=>JSON.stringify({key:buf.toString('hex'),m,ref,seed:id,triples:selected,word})).join('\n')+'\n');
    stats[name]={classes:map.size,markings:cases.reduce((a,r)=>a+r.m,0)};
}
fs.writeFileSync(local('reference.json'),JSON.stringify(stats,null,2));console.log(stats);

