'use strict';
// Direct integer equilibrium replay at every vertex of the core.
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const assert=require('node:assert/strict');
const data=fs.readFileSync(process.argv[2]||path.join(__dirname,'1154.txt'));
assert.equal(crypto.createHash('sha256').update(data).digest('hex'),
  'e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41');
const points=data.toString().trim().split(/\r?\n/).map(line=>line.split(/\s+/).map(Number))
  .filter(v=>!v.some(x=>Math.abs(x)===38)).map(v=>v.map(x=>x/11));
const n=points.length;
assert.equal(n,1106);
assert(points.every(v=>v.length===13 && v.every(Number.isSafeInteger) && v.reduce((s,x)=>s+x*x,0)===16));
const indices=new Map(points.map((v,i)=>[v.join(','),i]));
const actions=JSON.parse(fs.readFileSync(path.join(__dirname,'actions.json')));
const permutations=[];
for(const {permutation,flip} of actions) {
  assert.deepEqual([...permutation].sort((a,b)=>a-b),Array.from({length:12},(_,i)=>i));
  for (const height of [-1,1]) {
    const perm=points.map(v=>{
      const w=Array(13).fill(0);
      for(let i=0;i<12;i++){
        const j=permutation[i];w[j]=(flip>>j&1) ? -v[i] : v[i];
      }
      w[12]=height*v[12];return indices.get(w.join(','));
    });
    assert(perm.every(Number.isInteger) && new Set(perm).size===n);
    permutations.push(perm);
  }
}
const weights=JSON.parse(fs.readFileSync(path.join(__dirname,'weights.json')));
const seen=new Set(), residual=points.map(()=>Array(13).fill(0n));
let edges=0, min=Infinity, max=-Infinity;
for(let i=0; i<n; i++)for(let j=i+1;j<n;j++){
  const p=points[i],q=points[j];
  const inner=p.reduce((s,x,k)=>s+x*q[k],0);
  assert(inner<=8);
  if(inner!==8)continue;
  const orbit=Math.min(...permutations.map(a=>n*Math.min(a[i],a[j])+Math.max(a[i],a[j])));
  const w=BigInt(weights[orbit]);assert(w>0n);
  min=Math.min(min,Number(w));max=Math.max(max,Number(w));
  for(let k=0;k<13;k++) {
    residual[i][k]+=w*BigInt(2*q[k]-p[k]);
    residual[j][k]+=w*BigInt(2*p[k]-q[k]);
  }
  seen.add(orbit);edges++;
}
assert(residual.every(row=>row.every(x=>x===0n)));
assert.equal(edges,59568);assert.equal(seen.size,Object.keys(weights).length);
console.log(JSON.stringify({points:n,contacts:edges,orbits:seen.size,minWeight:min,maxWeight:max,equations:n*13,nonzeroResiduals:0}));
