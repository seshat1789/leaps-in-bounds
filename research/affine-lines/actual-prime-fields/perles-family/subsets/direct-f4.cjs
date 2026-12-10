// Directly count ten-point subsets by adding every point to every projective image
// of one Perles configuration in PG(2,4). Field elements a+b*t are encoded as a+2*b.
const assert = require("node:assert/strict");
const mul = [[0,0,0,0], [0,1,2,3], [0,2,3,1], [0,3,1,2]];
const base = [[1,0,0],[0,1,0],[1,2,0],[2,1,0],[0,0,1],[1,0,1],[0,1,1],[1,2,1],[2,1,1]];
const encode = ([x,y,z]) => x + 4*y + 16*z;
const projective = [];
const pointIndex = new Map();
for (let i = 1; i < 64; i++) {
  const v = [i & 3, (i >> 2) & 3, (i >> 4) & 3];
  if (v.find(x => x !== 0) !== 1) continue;
  const index = projective.length;
  projective.push(v);
  for (const scalar of [1,2,3]) {
    pointIndex.set(encode(v.map(x => mul[x][scalar])), index);
  }
}
assert.equal(projective.length, 21);

function cross(a,b) {
  return a.map((_,i) => mul[a[(i+1)%3]][b[(i+2)%3]] ^ mul[a[(i+2)%3]][b[(i+1)%3]]);
}
function dot(a,b) {
  return mul[a[0]][b[0]] ^ mul[a[1]][b[1]] ^ mul[a[2]][b[2]];
}
const bases = new Set();
let groupOrder = 0;
for (let id = 1; id < 4**9; id++) {
  const entries = Array.from({length: 9}, (_, j) => (id >> (2*j)) & 3);
  if (entries.find(x => x !== 0) !== 1) continue;
  const matrix = [entries.slice(0,3), entries.slice(3,6), entries.slice(6,9)];
  if (dot(cross(matrix[0], matrix[1]), matrix[2]) === 0) continue;
  groupOrder++;
  let mask = 0;
  for (const v of base) {
    const index = pointIndex.get(encode(matrix.map(row => dot(row,v))));
    assert(index !== undefined);
    mask |= 1 << index;
  }
  bases.add(mask);
}
assert.equal(groupOrder, 60480);
assert.equal(bases.size, 30240);
const occurrences = new Map();
for (const mask of bases) {
  for (let i = 0; i < 21; i++) {
    const bit = 1 << i;
    if (mask & bit) continue;
    const set = mask | bit;
    occurrences.set(set, (occurrences.get(set) ?? 0) + 1);
  }
}
const histogram = {};
for (const n of occurrences.values()) histogram[n] = (histogram[n] ?? 0) + 1;
assert.deepEqual(histogram, {1:60480, 2:120960, 5:6048, 6:5040});
assert.equal(occurrences.size, 192528);
console.log({groupOrder, bases: bases.size, subsets: occurrences.size, histogram});
