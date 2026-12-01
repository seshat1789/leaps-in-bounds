'use strict';
// An old secant cuts the chosen projective line in a ray. Between consecutive
// unoriented cuts, all 36 signs stay constant. A sum of adjacent oriented
// representatives gives an interior point. At the final cut use the antipode.
function cross(a,b){
    return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
}
function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
function gcd(a,b){while(b)[a,b]=[b,a%b];return a<0n?-a:a;}
function primitive(point){
    const divisor=point.reduce(gcd,0n);
    return divisor?point.map(x=>x/divisor):null;
}
function normalize(word){
    const leading=word.replaceAll('0','')[0];
    return leading==='-'?word.replace(/[+-]/g,v=>v==='+'?'-':'+'):word;
}
function placements(parent,flat){
    const joins=[];
    for(let b=1;b<9;b++)for(let a=0;a<b;a++)joins.push(cross(parent[a],parent[b]));
    const normal=cross(parent[flat[0]],parent[flat[1]]);
    const omit=normal.findIndex(x=>x!==0n), x=(omit+1)%3,y=(omit+2)%3;
    const points=new Map();
    for(const join of joins){
        let q=primitive(cross(join,normal));
        if(!q)continue;
        if(q[y]<0n||(!q[y]&&q[x]<0n))q=q.map(t=>-t);
        points.set(q.join(','),q);
    }
    const sorted=[...points.values()].sort((a,b)=>{
        const d=a[x]*b[y]-b[x]*a[y];
        return d<0n?1:d>0n?-1:0;
    });
    const suffixes=new Set();
    for(let i=0;i<sorted.length;i++){
        const a=sorted[i],b=sorted[(i+1)%sorted.length],side=i===sorted.length-1?-1n:1n;
        for(const q of [a,primitive(a.map((t,j)=>t+side*b[j]))]){
            if(!q)continue;
            const word=joins.map(join=>{
                const value=dot(join,q);
                return value===0n?'0':value>0n?'+':'-';
            }).join('');
            suffixes.add(normalize(word));
        }
    }
    return suffixes;
}
module.exports={placements,normalize};
