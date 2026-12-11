'use strict';
// Certification of continuous saturation of the 604-center configuration.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const bytes=fs.readFileSync(process.argv[2]||path.join(__dirname,'../../source/einstein604-d11-N604.json'));
assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),'25b0cd72351462ee3f74d10621212735d91d94161b8757c405b83e406786b6e6');
const points=JSON.parse(bytes).scaledPointsZSqrt2, keys=new Set(points.map(v=>JSON.stringify(v)));
assert.equal(keys.size,604);
const I=Array.from({length:8},(_,i)=>i), tails=[0,1,2],frame=[[2,1,2],[2,-2,-1],[1,2,-2]];
const pairs=[[0,6],[1,4],[2,5],[3,7]],layers=[[],[],[]],headBlocks=[];
function requireRow(head,integralTail=[0,0,0],irrationalTail=[0,0,0]){
 const v=Array.from({length:11},()=>[0,0]);
 for(const [i,n] of head)v[i][0]=n;
 for(const i of tails)v[8+i]=[integralTail[i],irrationalTail[i]];
 assert(keys.has(JSON.stringify(v)));
}
const sign=i=>i?1:-1;
for(const i of I)for(const e of [-1,1])requireRow([[i,6*e]]);
for (const i of tails)for(const j of tails){
 assert.equal(frame[i].reduce((s,n,k)=>s+n*frame[j][k],0),i===j?9:0);
 if(i<j)for(const e of [-1,1])for(const f of [-1,1])
   requireRow([],undefined,frame[i].map((n,k)=>e*n+f*frame[j][k]));
}
for(const pair of pairs)for(const u of frame)for(const a of [-1,1])for(const b of [-1,1])for(const e of [-1,1])
 requireRow([[pair[0],3*a],[pair[1],3*b]],undefined,u.map(v=>e*v));
const seen=new Set();
for(const p of points){
 if(p.some((v,i)=>v[1]!==0 || ![0,3,-3].includes(v[0])))continue;
 const s=Array.from({length:11},(_,i)=>i).filter(i=>p[i][0]!==0);
 if(s.length!==4 || seen.has(s.join()))continue;seen.add(s.join());
 for(let mask=0;mask<16;mask++){
   const h=[],t=[0,0,0];
   s.forEach((v,j)=>{const a=3*sign(mask>>j&1);if(v<8)h.push([v,a]);else t[v-8]=a});
   requireRow(h,t);
 }
 const head=s.filter(v=>v<8);
 if(head.length===4)headBlocks.push(head);
 else {assert.equal(head.length,3);layers[s[3]-8].push(head);}
}
assert.equal(headBlocks.length,6);assert.deepEqual(layers.map(l=>l.length),[8,8,8]);

// Rank tuples below are zero based. A block qualifies if its increasingly
// sorted ranks are componentwise at most the tuple. The tests below check
// every rank flag directly against the source supports.
const cuts={
  pairs:[[0,7],[1,6],[2,5],[3,4]],
  blocks:[[0,1,6,7],[0,2,5,7],[0,3,4,7],[1,2,5,6],[1,3,4,6],[2,3,4,5]],
  every:[[0,2,7],[0,3,6],[0,4,5],[1,2,6],[1,3,5],[2,3,4]],
  two:[[0,2,6],[0,3,5],[1,2,5],[1,3,4]],
  all:[[0,2,5],[0,3,4],[1,2,4]]
};
function* permutations(xs){
  if(!xs.length){yield [];return;}
  for(const x of xs)for(const rest of permutations(xs.filter(a=>a!==x)))yield [x,...rest];
}
const mixed=[...layers.flat(),...headBlocks.flatMap(b=>b.map(x=>b.filter(i=>i!==x)))];
for(const l of layers)for(const i of I)assert.equal(l.filter(t=>t.includes(i)).length,3);
let rankOrders=0;
for(const order of permutations(I)){
  rankOrders++;
  const rank=I.map(i=>order.indexOf(i)),ranked=S=>S.map(b=>b.map(i=>rank[i]).sort((a,b)=>a-b));
  const covers=(S,Q)=>Q.every(q=>S.some(b=>b.every((v,i)=>v<=q[i])));
  assert(covers(ranked(pairs),cuts.pairs));
  assert(covers(ranked(headBlocks),cuts.blocks));
  const L=layers.map(ranked);
  for(const i of tails){
    assert(covers(L[i],cuts.every));
    assert(covers(L[i].concat(L[(i+1)%3]),cuts.two));
  }
  assert(covers(L.flat(),cuts.all));
  assert(covers(ranked(mixed),[[0,1,3]]));
  const paired=pairs.some(p=>p.includes(order[0])&&p.includes(order[1]));
  if(!paired)for(const l of L)assert(covers(l,[[0,1,7]]));
  const topFourPair=pairs.some(p=>p.every(i=>rank[i]<4));
  if(!topFourPair)assert(covers(L.flat(),[[0,1,3]]));
}
assert.equal(rankOrders,40320);
// Certified intersection of a simplex with exact integer halfspaces in
// homogeneous coordinates. Two vertices are adjacent exactly when their
// smallest common face contains just the two vertices.
const abs=a=>a<0n?-a:a,gcd=(a,b)=>b?gcd(b,a%b):abs(a);
const bit=j=>1n<<BigInt(j),pc=a=>{let n=0;while(a){n++;a&=a-1n;}return n};
const K=Array.from({length:11},(_,i)=>i);
function doubleDescription(rows){
  const all=bit(12)-1n;
  // Variables are 8 sorted head gaps plus 3 sorted tail gaps, all nonnegative.
  // Their total is y1+z1 ≤ 1/2+1/sqrt(2) < 2; start with this outer simplex.
  let vertices=Array.from({length:12},(_,k)=>({x:[...K.map(i=>i===k?2n:0n),1n],act:all^bit(k)}));
  for(const [j,row] of rows.entries()){
    const inside=[],outside=[],boundary=[],newbit=bit(12+j);
    for(const v of vertices){
      v.d=row.reduce((s,t,i)=>s+t*v.x[i],0n);
      if(v.d<0n)inside.push(v);
      else if(v.d>0n)outside.push(v);
      else{v.act|=newbit;boundary.push(v);}
    }
    const fresh=[];
    for(const u of inside)for(const v of outside){
      const active=u.act&v.act;
      if(pc(active)<10)continue; // codimension of an edge in dimension 11
      if(vertices.some(w=>w!==u&&w!==v&&(w.act&active)===active))continue;
      const raw=u.x.map((t,i)=>t*v.d-v.x[i]*u.d),g=raw.reduce(gcd);
      fresh.push({x:raw.map(t=>t/g),act:active|newbit});
    }
    vertices=[...inside,...boundary,...fresh];
  }
  return vertices;
}
function allFrames(){
  const out=new Map();
  for(const p of permutations(tails))for(let mask=0;mask<8;mask++){
    // The ordering and signs of frame rows do not affect any frame constraint.
    const matrix=frame.map(u=>p.map((c,k)=>u[c]*(mask>>k&1?-1:1)))
      .map(r=>r[0]<0?r.map(v=>-v):r).sort((a,b)=>a.join().localeCompare(b.join()));
    out.set(JSON.stringify(matrix),matrix);
  }
  return [...out.values()];
}
const zero=[0,0,0],ind=q=>I.map(i=>+q.includes(i));
function verifyBranch(M,kind){
  const rows=[];
  function row(c,t,d){
    let h=0,z=0;
    rows.push([...c.map(v=>h+=v),...t.map(v=>z+=v),-d].map(BigInt));
  }
  row(ind([0]).map(v=>2*v),zero,1);
  // Triple constraints carry the largest, second largest, or smallest |tail|.
  for(const [group,rank] of [[cuts.every,0],[cuts.two,1],[cuts.all,2]]){
    for(const q of group)row(ind(q),zero.map((_,j)=>+(j===rank)),1);
  }
  for(const q of cuts.blocks)row(ind(q),zero,1);
  row(ind([0,1,3]),zero,1);
  row(I.map(()=>3),[8,0,0],8);
  // Replace sqrt(2) by 24/17 downwards. M contains the integer numerator
  // of the rotation, whose denominator 3 gives right-hand side 51.
  function pair(q){
    for(const m of M)for(const e of [-1,1])row(ind(q).map(v=>51*v),m.map(v=>24*e*v),51);
  }
  for(const q of cuts.pairs)pair(q);
  for(let i=0;i<3;i++)for(let j=i+1;j<3;j++)for(const a of [-1,1])for(const b of [-1,1])
    row(I.map(()=>0),M[i].map((v,k)=>24*(a*v+b*M[j][k])),51);
  if(kind===0)pair([0,1]);
  else{
    row(ind([0,1,7]),[1,0,0],1);
    if(kind===1)pair([2,3]);
    else row(ind([0,1,3]),[0,0,1],1);
  }
  const vertices=doubleDescription(rows);let equal=0;
  for(const v of vertices){
    const y=v.x.slice(0,11),d=v.x[11];
    for(let i=6;i>=0;i--)y[i]+=y[i+1];
    for(let i=9;i>=8;i--)y[i]+=y[i+1];
    const norm=y.reduce((s,t)=>s+t*t,0n);
    assert(4n*norm<=3n*d*d);
    if(4n*norm===3n*d*d){
      equal++;
      assert(y.every((v,i)=>2n*v===(i<3?d:0n)));
    }
  }
  assert.equal(equal,1);
  return vertices.length;
}
const matrices=allFrames();assert.equal(matrices.length,4);assert(24**2<2*17**2);
const counts=matrices.map(M=>[0,1,2].map(k=>verifyBranch(M,k)));
// Enumerate the surviving equality vectors against every original point.
// Tails vanish, all first eight source coefficients are rational.
assert(points.every(p=>p.slice(0,8).every(v=>v[1]===0)));
const holeSupports=[];let holes=0,contacts=new Set();
for(let i=0;i<8;i++)for(let j=i+1;j<8;j++)for(let k=j+1;k<8;k++){
  const support=[i,j,k];let count=0;
  for(let mask=0;mask<8;mask++){
    const dots=points.map(p=>support.reduce((s,h,t)=>s+sign(mask>>t&1)*p[h][0],0));
    // Dot with the polar vector is numerator/12, so the upper limit is 6.
    if(dots.every(d=>d<=6)){count++;contacts.add(dots.filter(d=>d===6).length);}
  }
  if(count){assert.equal(count,8);holes+=count;holeSupports.push(support.map(i=>i+1));}
}
assert.equal(holes,64);
console.log(JSON.stringify({rankOrders,branchVertexCounts:counts,maximumSquaredNorm:'3/4',
  oneBasedHoleSupports:holeSupports,holeSignDirections:holes,contactsPerHole:[...contacts]},null,2));
