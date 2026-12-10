// Count setwise stabilizers by enumerating every projectivity of PG(2,4) and PG(2,5).
// The supplied tuples are (row, tenth point, fixed-base placements, Perles deletions, stabilizer).
const assert = require("node:assert/strict");
function verify(q, t, rows) {
  const elements = Array.from({length:q}, (_,i) => i);
  const sum = q === 4 ? (a,b) => a ^ b : (a,b) => (a+b) % 5;
  const neg = q === 4 ? a => a : a => (5-a) % 5;
  const table = [[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]];
  const mul = q === 4 ? (a,b) => table[a][b] : (a,b) => (a*b) % 5;
  const plane = [...elements.flatMap(x => elements.map(y => [x,y,1])),
                 ...elements.map(y => [1,y,0]), [0,1,0]];
  const code = ([x,y,z]) => x + q*y + q*q*z;
  const index = new Map();
  for (const [i,v] of plane.entries()) {
    for (const k of elements.slice(1)) index.set(code(v.map(x => mul(x,k))), i);
  }
  const dot = (a,b) => a.reduce((n,x,i) => sum(n,mul(x,b[i])),0);
  const cross = (a,b) => a.map((_,i) => {
    const j = (i+1)%3, k = (i+2)%3;
    return sum(mul(a[j],b[k]),neg(mul(a[k],b[j])));
  });
  const base = [[1,0,0],[0,1,0],[1,t,0],[t,1,0],[0,0,1],[1,0,1],[0,1,1],[1,t,1],[t,1,1]];
  const mask = pts => pts.reduce((n,v) => n | (1 << index.get(code(v))),0);
  const targets = rows.map(([,x]) => mask([...base,x]));
  const counts = rows.map(() => 0);
  let group = 0;
  // Normalize the first column, then scale the other two independent column representatives.
  for (const a of plane) for (const b of plane) for (const c of plane) {
    if (!dot(cross(a,b),c)) continue;
    for (const u of elements.slice(1)) for (const v of elements.slice(1)) {
      const matrix = a.map((_,i) => [a[i],mul(b[i],u),mul(c[i],v)]);
      const image = x => matrix.map(r => dot(r,x));
      const baseMask = mask(base.map(image));
      for (const [i,[,x]] of rows.entries()) {
        if ((baseMask | mask([image(x)])) === targets[i]) counts[i]++;
      }
      group++;
    }
  }
  const baseStabilizer = q === 4 ? 2 : 4;
  assert.equal(group,(q**3-1)*(q**3-q)*(q**3-q*q)/(q-1));
  for (const [i,[row,,placements,deletions,expected]] of rows.entries()) {
    assert.equal(counts[i],expected);
    // Compare the size of this single orbit with the independently derived total for its row.
    const allSets = (group/baseStabilizer)*placements/deletions;
    assert.equal(group/counts[i],allSets);
    console.log("q",q,"row",row,"stabilizer",counts[i],"orbit size = all sets",allSets);
  }
}
verify(4,2,[[3680,[2,2,1],1,6,12],[4600,[0,3,1],4,2,1],[4942,[0,2,1],4,2,1]]);
verify(5,3,[[3677,[2,2,1],2,1,2],[4821,[0,3,1],4,1,1]]);
