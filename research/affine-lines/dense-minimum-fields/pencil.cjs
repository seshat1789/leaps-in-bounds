'use strict';
const fs=require('node:fs');
function algebra(n){
    const labels=Array.from({length:n},(_,i)=>i),pairs=[],triples=[],four=[];
    for(let d=1;d<n;d++)for(let c=0;c<d;c++){
        pairs.push([c,d]);for(let b=0;b<c;b++){
            triples.push([b,c,d]);for(let a=0;a<b;a++)four.push([a,b,c,d]);
        }
    }
    const all=(1<<n)-1;
    function decode(word){
        if(word.length!==triples.length)throw Error('Incorrect bracket count');
        const m=new Int8Array(n**3);
        for(let i=0;i<triples.length;i++){
            const [a,b,c]=triples[i],s='-0+'.indexOf(word[i])-1;
            if(s< -1)throw Error('Unknown sign');
            m[(a*n+b)*n+c]=m[(b*n+c)*n+a]=m[(c*n+a)*n+b]=s;
            m[(b*n+a)*n+c]=m[(c*n+b)*n+a]=m[(a*n+c)*n+b]=-s;
        }
        return m;
    }
    function detector(m){return (a,b,c)=>m[(a*n+b)*n+c];}
    function classify(m,keepGroup=false){
        const at=detector(m),profiles=[],pencils=[],choices=[];
        function pencil(p,remaining){
            const anchor=remaining[0],basis=remaining.find(i=>at(p,anchor,i));
            if(basis===undefined)throw Error('Rank two used where a spanning pencil is required');
            const flips=remaining.map(i=>at(p,anchor,i)||at(p,i,basis)*at(p,anchor,basis));
            const gauge=Object.fromEntries(remaining.map((v,i)=>[v,flips[i]]));
            return remaining.slice().sort((i,j)=>-at(p,i,j)*gauge[i]*gauge[j]);
        }
        for(const p of labels){
            const ring=pencil(p,labels.filter(i=>i!==p)),groups=[];
            for(const i of ring){
                if(!groups.length||at(p,groups[groups.length-1][0],i))groups.push([]);
                groups[groups.length-1].push(i);
            }
            const signature=groups.map(g=>g.length).sort((a,b)=>a-b).join('');
            profiles[p]=signature;
            const weight=groups.length*(groups.length>2?2:1)*(2**groups.filter(g=>g.length>1).length);
            choices[p]=weight;pencils[p]=groups;
        }
        const frequencies=new Map();for(const t of profiles)frequencies.set(t,(frequencies.get(t)||0)+1);
        const pivot=labels.slice().sort((i,j)=>choices[i]*frequencies.get(profiles[i])-choices[j]*frequencies.get(profiles[j])||profiles[i].localeCompare(profiles[j],'en'))[0];
        let best=null,rep,rg,group=[],orderCount=0;
        function consider(seq){
            let frame;
            for(const q of four){
                const a=seq[q[0]],b=seq[q[1]],c=seq[q[2]],d=seq[q[3]];
                if(at(a,b,c)&&at(a,b,d)&&at(a,c,d)&&at(b,c,d)){frame=[a,b,c,d];break;}
            }
            if(!frame)throw Error('Disconnected near-pencil');
            const [a,b,c,d]=frame;
            const A=at(b,c,d),B=at(a,c,d),C=at(a,b,d),D=at(a,b,c),r=A*B*C*D;
            const g=[];g[a]=A*r;g[b]=B*r;g[c]=C*r;g[d]=D*r;
            for(const i of seq)if(!g[i]){
                for(const [u,v] of [[a,b],[a,c],[b,c],[a,d],[b,d],[c,d]]){
                    const s=at(u,v,i);
                    if(s){g[i]=s*g[u]*g[v];break;}
                }
                if(!g[i])throw Error('Could not normalize a column');
            }
            let out='',relation=best===null?-1:0,block=0,count=0;
            for(const [u,v,w] of triples){
                const i=seq[u],j=seq[v],k=seq[w];
                block=block*3+1+at(i,j,k)*g[i]*g[j]*g[k];
                if(++count===5){
                    if(!relation){relation=Math.sign(block-best.charCodeAt(out.length));if(relation>0)return;}
                    out+=String.fromCharCode(block);block=count=0;
                }
            }
            if(count){if(!relation){relation=Math.sign(block-best.charCodeAt(out.length));if(relation>0)return;}out+=String.fromCharCode(block);}
            if(relation<0){best=out;rep=seq.slice();rg=g;group=[];orderCount=0;}
            orderCount++;
            if(keepGroup){
                const perm=[],sign=[];
                for(let j=0;j<n;j++){perm[rep[j]]=seq[j];sign[rep[j]]=rg[rep[j]]*g[seq[j]];}
                group.push({perm,sign});
            }
        }
        for(const p of labels)if(profiles[p]===profiles[pivot]){
            const groups=pencils[p].map(t=>{
                if(t.length<3)return t;
                const s=labels.find(i=>i!==p&&!t.includes(i)),ring=pencil(s,[p,...t]);
                const k=ring.indexOf(p);
                return [...ring.slice(k+1),...ring.slice(0,k)];
            });
            for(let cut=0;cut<groups.length;cut++)for(const d of (groups.length>2?[1,-1]:[1])){
                const ord=[p];
                function visit(j){
                    if(j===groups.length){consider(ord);return;}
                    const t=groups[(groups.length+cut+j*d)%groups.length];
                    ord.push(...t);visit(j+1);ord.length-=t.length;
                    if(t.length>1){for(let k=t.length-1;k>=0;k--)ord.push(t[k]);visit(j+1);ord.length-=t.length;}
                }
                visit(0);
            }
        }
        return {key:Buffer.from(best,'latin1').toString('hex'),g:orderCount,group};
    }
    function chambers(m,actions){
        const at=detector(m),flats=new Map(),topes=new Set();
        function add(sign){let mask=0;for(let i=0;i<n;i++)if(sign[i]>0)mask|=1<<i;topes.add(Math.min(mask,mask^all));}
        for(const [a,b] of pairs){
            const z=labels.map(i=>at(a,b,i)),line=labels.filter(i=>!z[i]),flat=line.reduce((s,i)=>s|1<<i,0);
            if(flats.has(flat))continue;flats.set(flat,line.length);
            const q=labels.find(i=>z[i]!==0);
            for(const k of line)for(const d of [1,-1]){
                const sign=z.slice();for(const i of line)sign[i]=at(q,k,i)*d;
                sign[k]=1;add(sign);sign[k]=-1;add(sign);
            }
        }
        const F=1+[...flats.values()].reduce((s,k)=>s+k-1,0);
        if(topes.size!==F)throw Error('Chambers mismatch Euler count');
        let fixed=0,fp2=0,fp5=0,fixedLabel=0;
        for(const {perm,sign} of actions){
            let local=0;
            for(const t of topes){
                let out=0;
                for(let i=0;i<n;i++)if(((t>>i)&1)!==Number(sign[i]<0))out|=1<<perm[i];
                const f=Math.min(out,out^all);
                if(!topes.has(f))throw Error('Chamber set is not preserved');
                if(t===f)local++;
            }
            fixed+=local;
            if(perm.some((v,i)=>i===v))fixedLabel++;
            else if(perm.every((v,i)=>perm[v]===i))fp2++;
            else if(perm.every((v,i)=>perm[perm[perm[perm[v]]]]===i))fp5++;
        }
        if(fixed%actions.length)throw Error('Nonintegral tope orbit count');
        return {F,orbits:fixed/actions.length,fp2,fp5,fixedLabel};
    }
    return {decode,classify,chambers,triples};
}
module.exports={algebra};
