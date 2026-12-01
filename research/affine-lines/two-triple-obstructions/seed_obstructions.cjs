'use strict';
const fs=require('fs'),path=require('path');
const {canonical:uniform,tensor,triples:t9}=require('./uniform9.cjs');
const {canonical:separate}=require('./disjoint.cjs');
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
const labels=Array.from({length:10},(_,i)=>i),byGroup=new Map(),forward=new Map(),outputs={positive:new Map(),negative:new Map(),disjoint:new Map()};
let tested=0,surviving=0;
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
    for(let h=1;h<eligible.length;h++)for(let k=0;k<h;k++){
        const i=eligible[k],j=eligible[h],t=triples[i],u=triples[j],common=t.filter(q=>u.includes(q));
        if(common.length>1)continue;
        tested++;
        const rule=rules[id];
        if(!rule.required.includes(i)&&!rule.required.includes(j)&&rule.strict.some(t=>!t.includes(i)&&!t.includes(j)))surviving++;
        const word=seed.slice(0,i)+'0'+seed.slice(i+1,j)+'0'+seed.slice(j+1),mat=decode(word);
        const [standard,m]=independent(mat,frameData(mat)),ref=standard.toString('hex');
        let name,buf;
        if(!common.length){
            name='disjoint';const [key,x]=separate(mat,[t,u]);
            if(x!==m)throw Error('Disjoint marking error');
            buf=Buffer.alloc(17);buf.write(key,0,16,'latin1');buf[16]=m;
        }else ({name,buf}=sharedKey(mat,common[0],m));
        const key=buf.toString('hex');
        if(byGroup.has(ref)&&byGroup.get(ref)!==name+key)throw Error('Canonicalization split a class');
        if(forward.has(name+key)&&forward.get(name+key)!==ref)throw Error('Canonicalization merged classes');
        byGroup.set(ref,name+key);forward.set(name+key,ref);
        const map=outputs[name];
        if(!map.has(key))map.set(key,{buf,m,ref,id,i,j,word});
    }
}
const stats={tested,surviving,classes:byGroup.size};
for(const [name,map] of Object.entries(outputs)){
    const cases=[...map.values()].sort((a,b)=>Buffer.compare(a.buf,b.buf));
    fs.writeFileSync(local(name+'.bin'),Buffer.concat(cases.map(r=>r.buf)));

    stats[name]={classes:map.size,markings:cases.reduce((a,r)=>a+r.m,0)};
}
fs.writeFileSync(local('reference.json'),JSON.stringify(stats,null,2));console.log(stats);

