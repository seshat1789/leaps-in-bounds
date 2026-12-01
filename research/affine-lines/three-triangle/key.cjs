'use strict';
const {triples}=require('./canonical.cjs');
const labels=Array.from({length:10},(_,i)=>i);
const unpack=Array.from({length:243},(_,i)=>i.toString(3).padStart(5,'0').replace(/[012]/g,d=>'-0+'[d]));
function word(key){return Array.from(key,c=>unpack[c.charCodeAt(0)]).join('')}
function canon(chi,lines){
 const s=(a,b,c)=>chi[100*a+10*b+c],deg=labels.map(i=>lines.filter(t=>t.includes(i)).length);
 const corners=labels.filter(i=>deg[i]===2);
 if(corners.length!==3||deg.filter(x=>x===1).length!==3)return null;
 let best=null,ref,roots,g=0;
 function root(i){while(i!==roots[i])i=roots[i];return i}
 for(const t of lines){
  const a=t.find(i=>deg[i]===1),[h,k]=t.filter(i=>i!==a),third=corners.find(i=>i!==h&&i!==k);
  const pts=labels.filter(i=>!t.includes(i)),sign=labels.map(i=>s(a,h,i));
  pts.sort((i,j)=>-s(a,i,j)*sign[i]*sign[j]);
  for(const orderFin of [pts,pts.slice().reverse()])for(const [b,c] of [[h,k],[k,h]]){
   const f=orderFin.find(i=>deg[i]===0),frame=[b,c,third,f],fl=[];
   const minors=frame.map((_,j)=>s(...frame.filter((_,k)=>k!==j)));
   const prod=minors.reduce((v,p)=>v*p,1);if(!prod) throw Error('bad frame');
   frame.forEach((v,j)=>fl[v]=prod*minors[j]);
   for(const v of labels)if(!fl[v]){
    for(let i=0;i<3&&!fl[v];i++)for(let j=i+1;j<4&&!fl[v];j++)fl[v]=fl[frame[i]]*fl[frame[j]]*s(frame[i],frame[j],v);
    if(!fl[v])throw Error('gauge');
   }
   const order=[a,b,c,...orderFin];let out='',v=0,cmp=best===null?-1:0;
   for(let i=0;i<120;i++){
    const t=triples[i],x=order[t[0]],y=order[t[1]],z=order[t[2]];v=3*v+1+s(x,y,z)*fl[x]*fl[y]*fl[z];
    if(i%5===4){
     if(!cmp){const u=best.charCodeAt((i-4)/5);if(v>u){cmp=1;break}if(v<u)cmp=-1}
     out+=String.fromCharCode(v);v=0;
    }
   }
   if(cmp<0){best=out;ref=order;roots=labels.slice();g=1}
   else if(!cmp){g++;for(let j=0;j<10;j++)roots[root(order[j])]=root(ref[j])}
  }
 }
 return [best,new Set(labels.map(root)).size,g]
}
module.exports={canon,word};

