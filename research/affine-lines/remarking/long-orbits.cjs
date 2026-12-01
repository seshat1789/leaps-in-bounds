/* Canonicalize simple rank-3 chirotopes on ten elements using an independent
   reorientation gauge defined by a four-point frame. No element is marked. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const vertices = Array.from({length:10}, (_,i)=>i);
const triples=[];
for(let c=2;c<10;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)triples.push([a,b,c]);
const four=[];
for(let d=3;d<10;d++)for(let c=2;c<d;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)four.push([a,b,c,d]);
const pairs=[[0,1],[0,2],[1,2],[0,3],[1,3],[2,3]];
function decode(signs) {
    const chi=new Int8Array(1000);
    for(let i=0;i<120;i++){
        const [a,b,c]=triples[i];
        const value={'+':1,'-':-1,'0':0}[signs[i]];
        if(value===undefined)throw Error('invalid input');
        chi[100*a+10*b+c]=chi[100*b+10*c+a]=chi[100*c+10*a+b]=value;
        chi[100*a+10*c+b]=chi[100*c+10*b+a]=chi[100*b+10*a+c]=-value;
    }
    return chi;
}
function permutations(items,visit,i=0) {
    if(i===items.length){visit(items);return;}
    for(let j=i;j<items.length;j++){
        [items[i],items[j]]=[items[j],items[i]];
        permutations(items,visit,i+1);
        [items[i],items[j]]=[items[j],items[i]];
    }
}
function frameData(chi) {
    const pairCount=new Uint8Array(100);
    for(let [a,b,c] of triples) if(!chi[100*a+10*b+c]){
        pairCount[a*10+b]++;pairCount[b*10+a]++;
        pairCount[a*10+c]++;pairCount[c*10+a]++;
        pairCount[b*10+c]++;pairCount[c*10+b]++;
    }
    // Equitable color refinement on the graph of pair-flat sizes.
    let colors=vertices.map(()=>0);
    for(let k=0;k<10;k++){
        const keys=vertices.map(a=>String.fromCharCode(colors[a],...vertices.filter(b=>a!==b)
            .map(b=>16*pairCount[10*a+b]+colors[b]).sort((a,b)=>a-b)));
        const labels=[...new Set(keys)].sort();
        const next=keys.map(key=>labels.indexOf(key));
        if(new Set(colors).size===labels.length){colors=next;break;}
        colors=next;
    }
    const sizes=Array.from({length:10},(_,i)=>colors.filter(c=>c===i).length);
    const ranks=vertices.slice().sort((i,j)=>sizes[i]-sizes[j]||j-i);
    colors=colors.map(c=>ranks.indexOf(c));
    let minimum=Infinity,frames=[];
    for(const f of four){
        const [a,b,c,d]=f;
        if(!chi[100*a+10*b+c]||!chi[100*a+10*b+d]||!chi[100*a+10*c+d]||!chi[100*b+10*c+d])continue;
        const cs=f.map(i=>colors[i]).sort((a,b)=>a-b);
        const key=cs.reduce((v,c)=>v*10+c,0);
        if(key>minimum)continue;
        if(key<minimum){frames=[];minimum=key;}
        permutations([...f],q=>{
            if(q.every((a,i)=>colors[a]===cs[i]))frames.push(q.slice());
        });
    }
    if(!frames.length)throw Error('No projective frame');
    return [colors,frames];
}
function canonical(chi,data){
    const [colors,frames]=data;
    let best=null, representative=null,parent=null;
    function root(i){while(parent[i]!==i)i=parent[i];return i;}
    const gauges=new Int8Array(10),buf=new Uint8Array(24);
    for(const frame of frames){
        const [a,b,c,d]=frame;
        const qa=chi[100*b+10*c+d],qb=chi[100*a+10*c+d],qc=chi[100*a+10*b+d],qd=chi[100*a+10*b+c];
        const product=qa*qb*qc*qd;
        gauges[a]=qa*product;gauges[b]=qb*product;gauges[c]=qc*product;gauges[d]=qd*product;
        const tail=[];
        for(const x of vertices){
            if(x===a||x===b||x===c||x===d)continue;
            const face=pairs.map(([i,j])=>chi[frame[i]*100+frame[j]*10+x]*gauges[frame[i]]*gauges[frame[j]]);
            const s=face.find(v=>v!==0);
            gauges[x]=s;
            const key=face.reduce((v,t)=>3*v+1+t*s,colors[x]);
            tail.push([key,x]);
        }
        tail.sort((a,b)=>a[0]-b[0]);
        const groups=[];
        for(let i=0;i<tail.length;){
            let j=i+1;
            while(j<tail.length&&tail[j][0]===tail[i][0])j++;
            groups.push(tail.slice(i,j).map(pair=>pair[1]));
            i=j;
        }
        const order=frame.slice();
        function evaluate(){
            let relation=best?0:-1;
            let block=0,at=0;
            for(let i=0;i<120;i++){
                const [j,k,l]=triples[i],x=order[j],y=order[k],z=order[l];
                const value=1+chi[100*x+10*y+z]*gauges[x]*gauges[y]*gauges[z];
                block=block*3+value;
                if(i%5===4){
                    if(relation===0){
                        if(block>best[at])return;
                        if(block<best[at])relation=-1;
                    }
                    buf[at++]=block;block=0;
                }
            }
            if(relation<0){
                best=buf.slice();
                representative=order.slice();
                parent=vertices.slice();
            }else if(relation===0){
                for(let j=0;j<10;j++)parent[root(order[j])]=root(representative[j]);
            }
        }
        function next(i){
            if(i===groups.length){evaluate();return;}
            permutations(groups[i],perm=>{
                order.push(...perm);next(i+1);order.length-=perm.length;
            });
        }
        next(0);
    }
    return [Buffer.from(best),new Set(vertices.map(root)).size,vertices.filter((v)=>root(v)===v)];
}
module.exports={decode,frameData,canonical,triples};
