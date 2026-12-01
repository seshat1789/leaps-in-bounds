'use strict';
const fs=require('node:fs'),path=require('node:path');
const {pointKey}=require('./point-key.cjs'),{decode,triples}=require('./word.cjs');
const {enumerate,parseParent}=require('./extensions.cjs');
const args=process.argv.slice(2), dir=args[0];
const substitutions=(key,z)=>Buffer.from(key,'latin1');
const forbidden=new Map(),seenBad=new Set();
for(const line of fs.readFileSync(path.join(dir,'bad-words.txt'),'ascii').trim().split(/\r?\n/)){
    const [key,m]=pointKey(decode(line),triples.filter((_,i)=>line[i]==='0'));
    if(forbidden.has(key)&&forbidden.get(key)!==m)throw Error('Mark mismatch');
    forbidden.set(key,m);
}
const mask=(1n<<36n)-1n,stats={};
for(const name of ['positive','negative']){
    let raw=0,types=0,marked=0,excluded=0,excludedMarks=0;
    const parents=fs.readFileSync(path.join(dir,name+'-parents.txt'),'ascii').trim().split(/\r?\n/);
    const dst=fs.openSync(path.join(dir,name+'-eligible.bin'),'w');
    const control=[];
    for(const entry of parents){
        const [id,word]=entry.split(' '),zs=triples.slice(0,84).filter((_,j)=>word[j]==='0');
        const zero=zs.map(z=>triples.indexOf(z)),map=new Map();let n=0;
        parseParent(word);
        enumerate(s=>{
            let p=0n;for(let i=0;i<36;i++)if(s[i]==='+')p|=1n<<BigInt(i);
            const q=mask^p;if(q<p)p=q;
            const [k,m]=pointKey(decode(word+s),zs),r=map.get(k);
            if(r&&r.m!==m)throw Error('Mark inconsistency');
            if(!r||p<r.p)map.set(k,{m,p,ordinal:n});n++;
        });
        raw+=n;control.push(id+' '+n);
        for(const [k,r] of [...map].sort((a,b)=>a[1].ordinal-b[1].ordinal)){
            types++;marked+=r.m;
            if(forbidden.has(k)){
                if(forbidden.get(k)!==r.m||seenBad.has(k))throw Error('Obstruction key mismatch');
                seenBad.add(k);excluded++;excludedMarks+=r.m;continue;
            }
            const result=Buffer.alloc(19);for(let i=0;i<3;i++)result[i]=zero[i];
            for(let i=0;i<120;i++){
                const positive=i<84?word[i]==='+':Boolean((r.p>>BigInt(i-84))&1n);
                if(positive)result[3+(i>>3)]|=128>>(i&7);
            }
            result[18]=r.m;fs.writeSync(dst,result);
        }
    }
    fs.closeSync(dst);
    const controlBytes=control.join('\n')+'\n';
    stats[name]={parents:parents.length,raw,types,marked,excluded,excludedMarks,
        perParentRawSha256:require('node:crypto').createHash('sha256').update(controlBytes).digest('hex')};
}
if(seenBad.size!==forbidden.size)throw Error('Unmatched obstruction');
fs.writeFileSync(path.join(dir,'abstract.json'),JSON.stringify(stats,null,2));console.log(stats);
