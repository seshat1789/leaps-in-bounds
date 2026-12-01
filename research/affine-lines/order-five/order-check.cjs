'use strict';
// Independent colex-sign assembly and half-circle order checks.
const fs=require('fs'),path=require('path');
function cmb(n,k){let out=[];function go(cur,lo){if(cur.length===k){out.push(cur);return;}for(let i=lo;i<n;i++)go([...cur,i],i+1);}go([],0);return out;}
function scheme(n){
 const ts=cmb(n,3),I=Array.from({length:n},()=>Array.from({length:n},()=>new Int16Array(n)));
 ts.forEach(([a,b,c],i)=>{I[a][b][c]=I[b][c][a]=I[c][a][b]=i+1;I[b][a][c]=I[c][b][a]=I[a][c][b]=-i-1;});return {ts,I};
}
const small=scheme(6),big=scheme(10),perm=(i,k)=>(i<5?0:5)+(i%5+k+5)%5;
function get(w,s,a,b,c){let j=s.I[a][b][c];return j>0?w[j-1]:j<0?-w[-1-j]:0;}
function circle(w,s,p,n){
 const ids=[];for(let i=0;i<n;i++)if(i!==p)ids.push(i);
 const a=ids[0],x=[];let b=ids.find(i=>get(w,s,p,a,i)!==0);if(b===undefined)return false;
 const base=get(w,s,p,a,b);
 for(let i of ids){
  const side=get(w,s,p,a,i);x[i]=side||get(w,s,p,i,b)*base;
  if(!x[i])return false;
 }
 const rank=Array(n).fill(0);
 for(let i of ids)for(let j of ids)if(x[i]*x[j]*get(w,s,p,j,i)>0)rank[i]++;
 for(let i of ids)for(let j of ids)if(Math.sign(rank[j]-rank[i])!==x[i]*x[j]*get(w,s,p,i,j))return false;
 return true;
}
const old=small.ts.map((t,i)=>t[2]<5?i:-1).filter(i=>i>=0),suffix=small.ts.map((t,i)=>t[2]===5?i:-1).filter(i=>i>=0);
const sides=[];
for(let n=0;n<3**10;n++){
 let w=new Int8Array(20),u=n;for(let i of old){w[i]=u%3-1;u=Math.floor(u/3)}
 if(old.some(i=>w[i]!==get(w,small,...small.ts[i].map(j=>perm(j,1)))))continue;
 for(let k=0;k<59049;k++){
  let v=k;for(let i of suffix){w[i]=v%3-1;v=Math.floor(v/3)}
  if([0,1,2,3,4,5].every(p=>circle(w,small,p,6)))sides.push(w.slice());
 }
}
const maps=big.ts.map(t=>{
 const u=t.filter(i=>i<5),v=t.filter(i=>i>=5).map(i=>i-5);
 let which,a;
 if(u.length===3){which=0;a=u;}else if(v.length===3){which=1;a=v;}
 else if(u.length===2){which=0;a=[...u.map(j=>(j-v[0]+5)%5),5];}
 else {which=1;a=[...v.map(j=>(j-u[0]+5)%5),5];}
 return [which,small.I[a[0]][a[1]][a[2]]];
});
const chunks=sides.map(w=>[0,1].map(q=>Int8Array.from(maps.map(([s,j])=>s!==q?0:j>0?w[j-1]:-w[-j-1]))));
const w=new Int8Array(120);let count=0;const signs=[];
const col=big.ts.map((t,i)=>[100*t[2]+10*t[1]+t[0],i]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]);
for(let [x] of chunks)for(let [,y] of chunks){
 for(let i=0;i<120;i++)w[i]=x[i]+y[i];
 if(!circle(w,big,0,10)||!circle(w,big,5,10))continue;
 count++;signs.push(col.map(i=>'-0+'[1+w[i]]).join(''));
}
signs.sort();fs.writeFileSync(path.join(__dirname,'all-valid.txt'),signs.join('\n')+'\n');
console.log(sides.length,count);
