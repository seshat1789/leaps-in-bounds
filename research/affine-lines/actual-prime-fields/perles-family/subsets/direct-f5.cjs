// Enumerate every nine-point Perles base in PG(2,5) by its unique four-point line,
// then count the distinct ten-point sets obtained by adjoining one more point.
const assert = require("node:assert/strict");
const p = 5;
const mod = n => (n % p + p) % p;
const scalars = [0,1,2,3,4];
const inv = [0,1,3,2,4];
const points = [...scalars.flatMap(x => scalars.map(y => [x,y,1])),
                ...scalars.map(y => [1,y,0]), [0,1,0]];
const numbers = new Map(points.map((v,i) => [v.join(","),i]));
function number(v) {
  const scale = v[2] || v[0] || v[1];
  assert(scale);
  return numbers.get(v.map(x => mod(x*inv[scale])).join(","));
}
const affine = points.slice(0,25);
const vectors = affine.filter(([x,y]) => x || y);
function shifted(origin, a, b, x, y) {
  return [mod(origin[0]+x*a[0]+y*b[0]), mod(origin[1]+x*a[1]+y*b[1]), 1];
}
function direction(a,b,x,y) {
  return [mod(x*a[0]+y*b[0]), mod(x*a[1]+y*b[1]), 0];
}
const fixedHorizon = new Set();
const t = 3;
for (const origin of affine) for (const a of vectors) for (const b of vectors) {
  if (!mod(a[0]*b[1]-a[1]*b[0])) continue;
  let mask = 1 << number(origin);
  for (const [x,y] of [[1,0],[0,1],[1,t],[t,1]]) {
    mask |= 1 << number(shifted(origin,a,b,x,y));
    mask |= 1 << number(direction(a,b,x,y));
  }
  fixedHorizon.add(mask);
}
assert.equal(fixedHorizon.size,3000);

const standardBases = [...fixedHorizon].map(mask =>
  points.map((_,i) => i).filter(i => mask & (1 << i)));
const occurrences = new Map();
for (const line of points) {
  // A projective basis with its first two vectors on the new horizon maps the
  // standard horizon there. A single such map carries over every fixed-horizon base.
  const dot = v => mod(v.reduce((s,x,i) => s + x*line[i],0));
  const [a,b] = points.filter(v => !dot(v));
  const c = points.find(v => dot(v));
  const images = points.map(([x,y,z]) => number(a.map((u,i) => mod(x*u+y*b[i]+z*c[i]))));
  assert.equal(new Set(images).size,31);
  for (const base of standardBases) {
    const mask = base.reduce((bits,i) => bits | (1 << images[i]),0);
    for (let i = 0; i < 31; i++) {
      if (mask & (1 << i)) continue;
      const key = mask | (1 << i);
      occurrences.set(key,(occurrences.get(key) ?? 0)+1);
    }
  }
}
const histogram = {};
for (const n of occurrences.values()) histogram[n] = (histogram[n] ?? 0)+1;
assert.deepEqual(histogram,{1:1953000,5:18600});
assert.equal(occurrences.size,1971600);
console.log({bases:31*fixedHorizon.size,subsets:occurrences.size,histogram});
