'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const [modules,parentsPath,seedsPath,witnessPath,outPath,wordsPath]=process.argv.slice(2);
const {setBracket,labels,colex,projectiveClass}=require(path.resolve(modules,'canonical.cjs'));
const {enumerate,pairs}=require(path.resolve(modules,'extensions.cjs'));
const triples=colex(labels,3), oldTriples=colex(labels.slice(0,9),3);
const asSign=c=>'-0+'.indexOf(c)-1;
const pointMask=triples.map(t=>t.reduce((m,p)=>m|1<<p,0));
function fill(M,indices,word){indices.forEach(([a,b,c],i)=>setBracket(M,a,b,c,asSign(word[i])));}
function previous(){
    const keys=new Set();let marks=0;
    for(const parent of fs.readFileSync(parentsPath,'ascii').trim().split(/\s+/)){
        const M=new Int8Array(1000);fill(M,oldTriples,parent);
        for(const suffix of enumerate(M)){
            if(!suffix.includes('0')&&!parent.includes('0'))continue;
            pairs.forEach(([a,b],i)=>setBracket(M,a,b,9,asSign(suffix[i])));
            const result=projectiveClass(M);
            if(!keys.has(result.key)){keys.add(result.key);marks+=result.markingOrbits;}
        }
    }
    if(keys.size!==307280||marks!==3071408)throw Error('Incorrect forbidden-minor census');
    return keys;
}
const tripleIndex=Array.from({length:10},(_,p)=>triples.flatMap((t,i)=>{
    if(!t.includes(p))return [];
    const rest=t.filter(v=>v!==p),offset=rest[0]*100+rest[1]*10;
    // The target bracket has p last. Store its permutation relative to colex.
    return [{i,offset,parity:t[1]===p ? -1 : 1}];
}));
// Test if one infinitesimal tangent displacement at p restores all incident
// target signs. The signed rays through old q and infinitesimal sides toward
// old r hit every region of the central pencil of incident flat lines at p.
function resolvableAt(M,target,p,zero){
    const incidents=tripleIndex[p].filter(item=>zero[item.i]);
    if(!incidents.length)return null;
    const constraints=incidents.map(({i,offset,parity})=>[offset,target[i]*parity]);
    for(const q of labels)if(q!==p)for(const d of [1,-1]){
        let open=true; const ties=[];
        for(const [off,required] of constraints){
            const direction=M[off+q]*d;
            if(direction===0)ties.push([off,required]);
            else if(direction!==required){open=false;break;}
        }
        if(!open)continue;
        if(!ties.length)return incidents;
        for(const r of labels)if(r!==q && r!==p)for(const e of [1,-1]){
            if(ties.every(([off,required])=>M[off+r]*e===required))return incidents;
        }
    }
    return null;
}
function canResolve(M,target,zero,removed){
    const restored=[];
    let remaining=removed;
    while(remaining>0){
        const old=remaining;
        for(const p of labels){
            const changes=resolvableAt(M,target,p,zero);
            if(!changes)continue;
            for(const {i} of changes){
                setBracket(M,...triples[i],target[i]);zero[i]=0;restored.push(i);remaining--;
            }
        }
        if(old===remaining)break;
    }
    for(const i of restored){setBracket(M,...triples[i],0);zero[i]=1;}
    return remaining===0;
}
function classify(M,largest){
    // A projective near-pencil has no four-point frame. The off-line point
    // and the nine collinear points form its two marking orbits.
    return largest===9 ? {key:'near-pencil',markingOrbits:2} : projectiveClass(M);
}
function longestLine(M){
    let m=0;
    for(let i=0;i<10;i++)for(let j=i+1;j<10;j++)
        m=Math.max(m,labels.filter(k=>M[100*i+10*j+k]===0).length);
    return m;
}
const words=wordsPath?fs.openSync(wordsPath,'w'):null;
const known=previous(), found=new Map(), provedAll=new Map(), uniform=new Set();
const witnesses=new Map(), seenReal=new Set(), deferred=new Set();
for(const line of fs.readFileSync(witnessPath,'utf8').trim().split(/\r?\n/)){
    const word=JSON.parse(line).chi,M=new Int8Array(1000);
    fill(M,triples,word);
    const {key,markingOrbits}=classify(M,longestLine(M));
    if(witnesses.has(key)||known.has(key))throw Error('Repeated or obstructed witness');
    witnesses.set(key,markingOrbits);
}
if(witnesses.size!==314)throw Error('Expected the 314 independently checked witnesses');
const stages=Array.from({length:10},()=>({tested:0,bfp:0,displacement:0,unproved:0,newClasses:0,markings:0}));
const seeds=JSON.parse(fs.readFileSync(seedsPath,'utf8'));
for(const seed of seeds){
    const target=[...seed.chi].map(asSign);
    const M=new Int8Array(1000);fill(M,triples,seed.chi);
    const uniformKey=projectiveClass(M).key;
    if(uniform.has(uniformKey))throw Error('Uniform seed collision');
    uniform.add(uniformKey);
    const flats=seed.flats.map(mask=>({mask, size:labels.filter(i=>mask&1<<i).length,
        ids:pointMask.flatMap((m,i)=>(m&mask)===m?[i]:[])}));
    const zero=new Uint8Array(120);
    function visit(start,used,removed,maxSize){
        for(let i=start;i<flats.length;i++){
            const f=flats[i];
            if(used.some(g=>{const x=g&f.mask;return x&(x-1);}))continue;
            for(const s of f.ids){zero[s]=1;setBracket(M,...triples[s],0);}
            const n=removed+f.ids.length, largest=Math.max(maxSize,f.size), stats=stages[largest];
            stats.tested++;
            const direct=seed.protected.every(s=>!zero[s])&&seed.strict.some(([a,b])=>!zero[a]&&!zero[b]);
            let proved=direct;
            if(direct)stats.bfp++;
            else if(canResolve(M,target,zero,n)){proved=true;stats.displacement++;}
            else stats.unproved++;
            const {key,markingOrbits}=classify(M,largest);
            if(proved){
                if(witnesses.has(key))throw Error('Obstruction conflicts with coordinates');
                if(words!==null&&!provedAll.has(key)){
                    const signed=triples.map(([a,b,c])=>'-0+'[1+M[100*a+10*b+c]]).join('');
                    fs.writeSync(words,signed+' '+markingOrbits+'\n');
                }
                provedAll.set(key,markingOrbits);
                if(!known.has(key)&&!found.has(key)){
                    found.set(key,markingOrbits);
                    stats.newClasses++;stats.markings+=markingOrbits;
                }
            } else if(witnesses.has(key))seenReal.add(key);
            else deferred.add(key);
            used.push(f.mask);visit(i+1,used,n,largest);used.pop();
            for(const s of f.ids){zero[s]=0;setBracket(M,...triples[s],target[s]);}
        }
    }
    visit(0,[],0,0);
    if(uniform.size%25===0)console.log(uniform.size,'seeds;',found.size,'additional nonuniform classes');
}
const hash=crypto.createHash('sha256');
for(const key of [...found.keys()].sort()){hash.update(Buffer.from(key,'utf16le'));hash.update(Buffer.from([found.get(key)]));}
const marks=stages.reduce((s,t)=>s+t.markings,0);
if(seenReal.size!==witnesses.size || [...deferred].some(k=>!provedAll.has(k)))
    throw Error('Some realizable representatives or specializations remain unmatched');
if(words!==null)fs.closeSync(words);
const provedMarks=[...provedAll.values()].reduce((s,n)=>s+n,0);
const realMarks=[...witnesses.values()].reduce((s,n)=>s+n,0);
const result={uniformSeeds:uniform.size,additionalClasses:found.size,additionalMarkings:marks,
    nonuniformClasses:provedAll.size+witnesses.size,nonrealizableClasses:provedAll.size,
    realizableClasses:witnesses.size,nonrealizableMarkings:provedMarks,realizableMarkings:realMarks,
    upperAfter:947240485-marks,byLargestFlat:stages,sortedKeyAndMarkSha256:hash.digest('hex')};
fs.writeFileSync(outPath,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
