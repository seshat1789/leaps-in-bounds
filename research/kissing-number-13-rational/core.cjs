'use strict';
// Exact finite certificate for a uniform continuous polar-radius bound.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const data = fs.readFileSync(process.argv[2] || path.join(__dirname, '1154.txt'));
assert.equal(crypto.createHash('sha256').update(data).digest('hex'),
  'e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41');
const input = data.toString().trim().split(/\r?\n/).map(line => line.split(/\s+/).map(Number));
const key = v => v.join(',');
const set = new Set(input.map(key));
const mask = xs => xs.reduce((sum, bit, i) => sum + (bit ? 1 << i : 0), 0);
const indices = Array.from({length: 12}, (_, i) => i);
const pc = Array(4096).fill(0);
for (let s=1; s<4096; ++s) pc[s] = pc[s>>1] + (s&1);
for (const z of [-44,44]) assert(set.has(key([...indices.map(() => 0),z])));
const blockSet = new Set(input.filter(v => v[12] === 0).map(v => mask(v.slice(0,12))));
assert.equal(blockSet.size,51);
const blocks = [...blockSet];
for (const b of blocks) {
  assert.equal(pc[b],4);
  for (let signs=b;;signs=(signs-1)&b) {
    assert(set.has(key([...indices.map(i => b>>i&1 ? signs>>i&1 ? -22 : 22 : 0),0])));
    if (!signs) break;
  }
}
for (const i of indices) {
  const links=blocks.filter(b=>b&(1<<i));
  for (let s=0;s<4096;++s) {
    if (pc[s]===3 && !(s&(1<<i))) assert(links.some(b=>pc[b&s]>=2));
  }
  for (const j of indices.filter(j=>j>i)) {
    const pair=(1<<i)|(1<<j);
    const rest=blocks.filter(b=>(b&pair)===pair).map(b=>b^pair);
    assert(rest.length>=4);
    for(let k=0;k<rest.length;++k)for(let l=0;l<k;++l)assert.equal(rest[k]&rest[l],0);
  }
}
const abs = a => a < 0n ? -a : a;
function gcd(a,b) { return b ? gcd(b,a%b) : abs(a); }
const covers = JSON.parse(fs.readFileSync(path.join(__dirname,'nine_covers.json')));
for (let s=0; s<4096; ++s) {
  if (pc[s] !== 9) continue;
  const terms=covers[s].map(([b,n,d]) => {
    assert(blockSet.has(b) && (b&s) === b && Number.isSafeInteger(n) && Number.isSafeInteger(d) && n>0 && d>0);
    return [b,BigInt(n),BigInt(d)];
  });
  const denom=terms.reduce((l,[, ,d]) => l/gcd(l,d)*d,1n);
  for (const i of indices) {
    const total=terms.reduce((t,[b,n,d]) => t + ((b>>i&1) ? n*(denom/d) : 0n),0n);
    assert.equal(total,(s>>i&1) ? denom : 0n);
  }
}
for (const z of [-22,22]) {
  const words=input.filter(v => v[12] === z && v.slice(0,12).every(x=>Math.abs(x)===11))
    .map(v=>mask(v.slice(0,12).map(x=>x<0)));
  for (let s=0;s<4096;++s) {
    assert(words.some(c=>pc[c^s]<=3));
    if (pc[s]===5) assert.equal(new Set(words.map(c=>c&s)).size,32);
  }
}
// The variables are the twelve ordered coordinate gaps and the height.
// Row coefficients below are the prefix sums of the coefficients in the
// ordered-coordinate inequalities. The thirteenth coefficient belongs to z.
function row(c,z) {
  let total=0;
  return [...c.map(a => BigInt(total+=a)),BigInt(z)];
}
const A=[
  row(indices.map(i=>i===0?15:0),6),
  row(indices.map(i=>0),2),
  row(indices.map(i=>i<9?4:0),0),
  row(indices.map(i=>i<3?-1:1),2),
  row(indices.map(i=>i<5?1:-1),2),
  row(indices.map(i=>+[0,2,3,11].includes(i)),0),
  row(indices.map(i=>+[0,1,6,9].includes(i)),0)
];
const rhs=[14n,1n,9n,2n,2n,1n,1n];
function combinations(n,k) {
  const out=[];
  function rec(start,a) {
    if(a.length===k) {out.push(a);return;}
    for(let i=start;i<=n-(k-a.length);++i) rec(i+1,[...a,i]);
  }
  rec(0,[]);
  return out;
}

// Fraction-free elimination on each candidate basis. In a bounded polytope
// with nonnegative variables, any vertex with k positive variables is fixed
// by k independent active rows restricted to its support.
function solve(rows,cols) {
  const n=rows.length;
  const M=rows.map(i=>[...cols.map(j=>A[i][j]),rhs[i]]);
  let previous=1n;
  for(let i=0;i<n;++i) {
    let pi=i;
    while(pi<n && M[pi][i]===0n) ++pi;
    if(pi===n)return;
    [M[i],M[pi]]=[M[pi],M[i]];
    if(i===n-1)break;
    const pivot=M[i][i];
    for(let j=i+1;j<n;++j) {
      for(let h=i+1;h<=n;++h) {
        const value=M[j][h]*pivot-M[j][i]*M[i][h];
        assert.equal(value%previous,0n);
        M[j][h]=value/previous;
      }
    }
    previous=pivot;
  }
  const den=abs(M[n-1][n-1]), x=Array(n);
  for(let j=n-1;j>=0;--j) {
    let v=den*M[j][n];
    for(let h=j+1;h<n;++h)v-=M[j][h]*x[h];
    assert.equal(v%M[j][j],0n);
    x[j]=v/M[j][j];
    if(x[j]<=0n)return;
  }
  for(let i=0;i<A.length;++i)
    if(x.reduce((s,v,j)=>s+v*A[i][cols[j]],0n)>rhs[i]*den)return;
  const full=Array(13).fill(0n);
  cols.forEach((v,i)=>{full[v]=x[i];});
  for(let i=10;i>=0;--i)full[i]+=full[i+1];
  return {num:full.reduce((s,v)=>s+v*v,0n),den:den*den};
}
let bestN=0n,bestD=1n, tested=1,feasible=1;
for(let k=1;k<=A.length;++k){
  const cols=combinations(13,k);
  for(const rows of combinations(A.length,k))for(const support of cols){
    ++tested;
    const v=solve(rows,support);
    if(!v)continue;
    ++feasible;
    if(v.num*bestD > bestN*v.den) {const g=gcd(v.num,v.den);bestN=v.num/g;bestD=v.den/g;}
  }
}
assert.equal(bestN*128n,125n*bestD);
console.log(JSON.stringify({candidateBases:tested,feasibleBases:feasible,maximumSquaredNorm:bestN+'/'+bestD}));

