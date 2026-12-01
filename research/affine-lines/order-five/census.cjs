'use strict';
const fs=require('fs'),path=require('path');
const {canonical,frameData,decode,triples}=require('./canonical.cjs');
const dir=__dirname,ids=Array.from({length:10},(_,i)=>i);
const idx=(a,b,c)=>100*a+10*b+c;
function set(m,a,b,c,x){
 m[idx(a,b,c)]=m[idx(b,c,a)]=m[idx(c,a,b)]=x;
 m[idx(b,a,c)]=m[idx(c,b,a)]=m[idx(a,c,b)]=-x;
}
const coords=[],gps=[];
for(const n of [5,6,10]){
 coords[n]=triples.filter(t=>t[2]<n);
 gps[n]=[];
 for(let p=0;p<n;p++){
  for(let d=0;d<n;d++)for(let c=0;c<d;c++)for(let b=0;b<c;b++)for(let a=0;a<b;a++){
   if(p===a||p===b||p===c||p===d)continue;
   gps[n].push([idx(p,a,b),idx(p,c,d),idx(p,a,c),idx(p,b,d),idx(p,a,d),idx(p,b,c)]);
  }
 }
}
function valid(m,n){
 for(const [a,b,c,d,e,f] of gps[n]){
  const x=m[a]*m[b],y=-m[c]*m[d],z=m[e]*m[f];
  if((x>0||y>0||z>0)!==(x<0||y<0||z<0))return false;
 }
 // Every pair is independent. All pairs on one dependent line have the identical closure.
 const lines=new Uint16Array(n*n);
 for(let b=0;b<n;b++)for(let a=0;a<b;a++){
  let mask=0;for(let i=0;i<n;i++)if(!m[idx(a,b,i)])mask|=1<<i;
  if(mask===(1<<n)-1)return false;
  lines[a*n+b]=lines[b*n+a]=mask;
 }
 for(let b=0;b<n;b++)for(let a=0;a<b;a++){
  const ln=lines[a*n+b];
  for(let x=0;x<n;x++)if(x!==a&&(ln>>x&1)&&lines[a*n+x]!==ln)return false;
 }
 return true;
}
const internal=[];
for(const x of [-1,0,1])for(const y of [-1,0,1]){
 const m=new Int8Array(1000);
 for(let k=0;k<5;k++)for(const [d,z] of [[2,x],[3,y]])set(m,k,(k+1)%5,(k+d)%5,z);
 if((x||y)&&!valid(m,5))continue;
 internal.push(m);
}
function liftSide(m,side){
 const a=new Int8Array(1000);let ix=[];
 for(const [i,j,k] of triples){
  const count=Number(i>=5)+Number(j>=5)+Number(k>=5);
  if(count===3*side){
   set(a,i,j,k,m[idx(i%5,j%5,k%5)]);continue;
  }
  if(count!==1+side)continue;
  const pair=side?[j,k]:[i,j],other=side?i:k;
  let u=(pair[0]%5-other%5+5)%5,v=(pair[1]%5-other%5+5)%5;
  set(a,i,j,k,m[idx(u,v,5)]);
 }
 return a;
}
const ext=[];
for(let t=0;t<internal.length;t++){
 const m=internal[t].slice(),sides=[];
 for(let code=0;code<59049;code++){
  let v=code;
  for(let b=1;b<5;b++)for(let a=0;a<b;a++){set(m,a,b,5,(v%3)-1);v=Math.floor(v/3);}
  if(valid(m,6))sides.push([liftSide(m,0),liftSide(m,1)]);
 }
 ext.push(sides);console.log('extensions',t,sides.length);
}
const norms=[];
for(const swap of [0,1])for(const mult of [1,2,3,4])for(let phase=0;phase<5;phase++)for(const fa of [-1,1])for(const fb of [-1,1]){
 const perm=ids.map(i=>5*((i<5?0:1)^swap)+((i%5*mult+(i<5?0:phase))%5));
 norms.push(triples.map(([a,b,c])=>[idx(perm[a],perm[b],perm[c]),(a<5?fa:fb)*(b<5?fa:fb)*(c<5?fa:fb)]));
}
const decomp=Array.from({length:1000},(_,i)=>i);
const known=new Set(),out=new Map();let total=0,passed=0,orbits=0;
const m=new Int8Array(1000);
for(let i=0;i<ext.length;i++)for(let j=0;j<ext.length;j++){
 for(const [aa] of ext[i])for(const [,bb] of ext[j]){
  total++;for(let k=0;k<1000;k++)m[k]=aa[k]+bb[k];
  if(!valid(m,10))continue;
  passed++;const word=triples.map(t=>'-0+'[1+m[idx(...t)]]).join('');
  if(known.has(word))continue;
  for(const norm of norms)known.add(norm.map(([k,s])=>'-0+'[1+s*m[k]]).join(''));
  orbits++;const [key,mark]=canonical(m,frameData(m)),t=key.toString('hex');
  if(!out.has(t))out.set(t,{key:t,markings:mark,word,zeros:word.split('0').length-1,normalizer_orbits:0});
  out.get(t).normalizer_orbits++;
 }
}
const reference=fs.readFileSync(path.join(dir,'all-valid.txt'),'ascii');
if([...known].sort().join('\n')+'\n'!==reference||known.size!==passed)throw Error('independent oriented word census mismatch');
const data=[...out.values()].sort((a,b)=>a.key.localeCompare(b.key));
fs.writeFileSync(path.join(dir,'five-words.jsonl'),data.map(x=>JSON.stringify(x)+'\n').join(''));
const report={internal:internal.length,extensions:ext.map(v=>v.length),pairs:total,passed,normalizer_orbits:orbits,classes:data.length};
fs.writeFileSync(path.join(dir,'census.json'),JSON.stringify(report,null,2));console.log(report);


