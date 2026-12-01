'use strict';
const fs=require('node:fs');
const {decode,triples}=require('./word.cjs');
const labels=Array.from({length:10},(_,i)=>i);
const buffer=fs.readFileSync(process.argv[2]);
if(buffer.length%19)throw Error('Partial record');
const orders={};
for(let offset=0;offset<buffer.length;offset+=19){
    let order=1;
    if(buffer[offset+18]!==10){
        const zeros=Array.from(buffer.subarray(offset,offset+3));
        const word=triples.map((_,i)=>zeros.includes(i)?'0':(buffer[offset+3+(i>>3)]&(128>>(i&7)))?'+':'-').join('');
        const chi=decode(word), at=(i,j,k)=>chi[100*i+10*j+k];
        const flatLabels=new Set(zeros.flatMap(i=>triples[i]));
        const o=labels.find(i=>!flatLabels.has(i)),ring=labels.filter(i=>i!==o),ref=ring[0];
        const ray=ring.map(i=>i===ref?1:at(o,ref,i)),f=Object.fromEntries(ring.map((v,i)=>[v,ray[i]]));
        ring.sort((i,j)=>-at(o,i,j)*f[i]*f[j]);
        const [a,b]=ring,c=ring.find(i=>at(a,b,i));
        order=0;
        const orbits=labels.map(i=>i);
        const root=i=>{while(orbits[i]!==i)i=orbits[i];return i;};
        for(let shift=0;shift<9;shift++)for(const d of [1,-1]){
            const p=[];p[o]=o;
            ring.forEach((v,i)=>{p[v]=ring[(shift+d*i+9)%9];});
            const ratio=(i,j,k)=>at(i,j,k)*at(p[i],p[j],p[k]);
            const A=ratio(a,b,c),B=ratio(o,b,c),C=ratio(o,a,c),D=ratio(o,a,b);
            if(!(A*B*C*D))continue;
            const g=[],t=A*B*C*D; g[o]=A*t;g[a]=B*t;g[b]=C*t;g[c]=D*t;
            for(const i of ring)if(!g[i])g[i]=ratio(o,a,i)*g[o]*g[a];
            if(triples.every(([i,j,k])=>at(i,j,k)===g[i]*g[j]*g[k]*at(p[i],p[j],p[k]))){
                order++;
                for(const i of labels)orbits[root(i)]=root(p[i]);
            }
        }
        if(order<1||new Set(labels.map(root)).size!==buffer[offset+18])throw Error('Pencil symmetry check failed');
    }
    orders[order]=(orders[order]||0)+1;
}
console.log(JSON.stringify(orders));
