'use strict';
const fs=require('node:fs'),path=require('node:path');
const [wordModule,source,groupsOut]=process.argv.slice(2);
const {decode,triples}=require(path.resolve(wordModule));
const labels=Array.from({length:10},(_,i)=>i),src=fs.readFileSync(source),seen=new Set(),groups=[];
for(let offset=0;offset<src.length;offset+=26){
    let word='';
    for(let i=0;i<120;i++)word+='-0+'[Math.floor(src[offset+Math.floor(i/5)]/3**(4-i%5))%3];
    const chi=decode(word),used=new Set(triples.filter((_,i)=>word[i]==='0').flat());
    const at=(a,b,c)=>chi[100*a+10*b+c];let best,representative,roots,group=0;
    const root=i=>{while(roots[i]!==i)i=roots[i];return i;};
    for(const pivot of labels.filter(i=>!used.has(i))){
        const ring=labels.filter(i=>i!==pivot),anchor=ring[0],flip=ring.map(i=>i===anchor?1:at(pivot,anchor,i));
        const g=Object.fromEntries(ring.map((v,i)=>[v,flip[i]]));
        ring.sort((i,j)=>-at(pivot,i,j)*g[i]*g[j]);
        for(let shift=0;shift<9;shift++)for(const d of [1,-1]){
            const order=[pivot,...ring.map((_,i)=>ring[(9+shift+d*i)%9])];
            const [p,a,b]=order,c=order.slice(3).find(i=>at(a,b,i));
            const A=at(a,b,c),B=at(p,b,c),C=at(p,a,c),D=at(p,a,b),f=A*B*C*D;
            const sign=[];sign[p]=A*f;sign[a]=B*f;sign[b]=C*f;sign[c]=D*f;
            for(const i of ring)if(!sign[i])sign[i]=at(p,a,i)*sign[p]*sign[a];
            let key='',relation=best===undefined?-1:0,block=0;
            for(let j=0;j<120;j++){
                const t=triples[j],x=order[t[0]],y=order[t[1]],z=order[t[2]];
                block=block*3+1+at(x,y,z)*sign[x]*sign[y]*sign[z];
                if(j%5===4){
                    if(!relation){const other=best.charCodeAt(key.length);relation=Math.sign(block-other);if(relation>0)break;}
                    key+=String.fromCharCode(block);block=0;
                }
            }
            if(relation<0){best=key;representative=order;roots=labels.slice();group=1;}
            else if(!relation){group++;for(let j=0;j<10;j++)roots[root(order[j])]=root(representative[j]);}
        }
    }
    if(seen.has(best)||new Set(labels.map(root)).size!==src[offset+24]||group<1||group>255)throw Error('Pencil audit failed');
    seen.add(best);groups.push(group);
}
fs.writeFileSync(groupsOut,Buffer.from(groups));
console.log({classes:seen.size,groupOrders:[...new Set(groups)].sort((a,b)=>a-b)});
