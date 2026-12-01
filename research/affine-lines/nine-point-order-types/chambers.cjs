'use strict';
const fs=require('fs'),path=require('path');
const [cache,size,output]=process.argv.slice(2),n=+size;
const labels=Array.from({length:n},(_,i)=>i),all=(1<<n)-1;
const triples=[];for(let c=2;c<n;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)triples.push([a,b,c]);
function norm(x){return (x&1)?all^x:x;}
const pop=Array.from({length:all+1},(_,x)=>x.toString(2).replace(/0/g,'').length);
function flats(w){
    const table=new Int32Array(n*n);
    for(let i=0;i<w.length;i++)if(w[i]==='0'){
        const [a,b,c]=triples[i],mask=(1<<a)|(1<<b)|(1<<c);
        table[a*n+b]|=mask;table[a*n+c]|=mask;table[b*n+c]|=mask;
    }
    return new Set(table);
}
function chambers(w){
    const chi=new Int8Array(n**3);
    const at=(a,b,c)=>chi[(a*n+b)*n+c];
    for(let j=0;j<w.length;j++){
        const [a,b,c]=triples[j],v=w[j]==='+'?1:w[j]==='-'?-1:0;
        chi[(a*n+b)*n+c]=chi[(b*n+c)*n+a]=chi[(c*n+a)*n+b]=v;
        chi[(b*n+a)*n+c]=chi[(a*n+c)*n+b]=chi[(c*n+b)*n+a]=-v;
    }
    const topes=new Set();
    for(const p of labels)for(const q of labels){
        if(p===q)continue;
        const r=labels.find(i=>at(p,q,i));
        for(const slope of [1,-1])for(const side of [1,-1]){
            let mask=0;
            for(const i of labels){
                const sign=at(p,q,i)||slope*at(p,r,i)||side;
                if(sign>0)mask|=1<<i;
            }
            topes.add(norm(mask));
        }
    }
    return topes;
}
const totals={};let sum=0,near=null;
for(const name of n===9?['positive','negative']:['eight']){
    const words=fs.readFileSync(path.join(cache,name+'-parents.txt'),'ascii').trim().split(/\r?\n/);
    const actions=new Map();
    for(const line of fs.readFileSync(path.join(cache,name+'-actions.txt'),'ascii').trim().split(/\r?\n/)){
        const [id,order,elements]=line.split(' ');actions.set(+id,[+order,elements.split(',')]);
    }
    for(const [i,w] of words.entries()){
        const lines=flats(w);lines.delete(0);
        let F=1+n*(n-1)/2;
        for(const L of lines){const k=pop[L];F-=(k-1)*(k-2)/2;}
        const v=actions.get(i);let group=v?v[1].length:1,B=F;
        if(v){
            const topes=chambers(w);if(topes.size!==F)throw Error('Tope count '+i);
            B=0;
            for(const act of v[1]){
                const a=[...act].map(ch=>ch.charCodeAt(0)-65);
                for(const t of topes){
                    let y=0;
                    for(let j=0;j<n;j++)if(((t>>j)&1)^Number(a[j]>=n))y|=1<<(a[j]%n);
                    y=norm(y);if(!topes.has(y))throw Error('Signed group action does not preserve topes');
                    if(y===t)B++;
                }
            }
            if(B%group)throw Error('Nonintegral Burnside');
            B/=group;
        }
        if([...lines].some(mask=>pop[mask]===n-1)){
            if(near||B!==1||group!==4*(n-1))throw Error('Near-pencil mismatch');
            near={name,i,F,group,orbits:B};
        }
        const bucket=name==='negative'?'nonreal':(i===456115?'irrational':'rational'); const sector=w.includes('0')?'degenerate':'uniform'; const index=bucket+'-'+sector; if(!totals[index])totals[index]={classes:0,faces:0,orbits:0};
        totals[index].classes++;totals[index].faces+=F;totals[index].orbits+=B;sum+=B;
    }
}
const r={n,sum,near,groupTotals:totals};
fs.writeFileSync(output,JSON.stringify(r,null,2));console.log({n,sum,near});


