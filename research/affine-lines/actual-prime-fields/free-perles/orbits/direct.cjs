// Direct orbit check in seven small projective planes. Run with Node.js.
const assert = require("node:assert/strict");
function finiteField(p, modulus) {
  const degree = modulus.length - 1;
  const q = p ** degree;
  const elements = Array.from({length: q}, (_, i) => i);
  const digits = elements.map(i =>
    Array.from({length: degree}, (_, k) => Math.floor(i / p ** k) % p));
  function pack(coefficients) {
    return coefficients.reduceRight((s, d) => s * p + (d % p + p) % p, 0);
  }
  const add = digits.map(a => digits.map(b => pack(a.map((x, i) => x + b[i]))));
  const mul = digits.map(a => digits.map(b => {
    const c = Array(2 * degree - 1).fill(0);
    for (let i = 0; i < degree; i++) {
      for (let j = 0; j < degree; j++) c[i+j] += a[i] * b[j];
    }
    for (let k = c.length-1; k >= degree; k--) {
      for (let j = 0; j < degree; j++) c[k-degree+j] -= c[k] * modulus[j];
    }
    return pack(c.slice(0, degree));
  }));
  assert(elements.slice(1).every(a => mul[a].includes(1)));
  const neg = elements.map(a => add[a].indexOf(0));
  return {q, elements, add, mul, neg};
}


function check(p, modulus, expected) {
  const {q, elements, add, mul, neg} = finiteField(p, modulus);
  const sum = (a,b) => add[a][b];
  const difference = (a,b) => sum(a, neg[b]);
  const times = (a,b) => mul[a][b];
  function cross(a,b) {
    return a.map((_, i) => {
      const j = (i+1) % 3, k = (i+2) % 3;
      return difference(times(a[j], b[k]), times(a[k], b[j]));
    });
  }
  const dot = (a,b) => a.reduce((s, x, i) => sum(s, times(x, b[i])), 0);
  const equalPoint = (a,b) => cross(a,b).every(x => x === 0);
  const roots = elements.filter(x => times(x,x) === sum(x,1));
  assert(roots.length > 0);
  for (const t of roots) {
    const points = [[1,0,0],[0,1,0],[1,t,0],[t,1,0],[0,0,1],[1,0,1],[0,1,1],[1,t,1],[t,1,1]];
    const affine = points.slice(4);
    const lines = points.flatMap((v,i) => points.slice(i+1).map(w => cross(v,w)));
    const free = elements.flatMap(x => elements.map(y => [x,y,1]))
                         .filter(v => lines.every(line => dot(line,v) !== 0));
    // Enumerate affine maps by the images of the origin and two basis points.
    const group = [];
    for (const origin of affine) for (const e of affine) for (const f of affine) {
      if (dot(cross(origin,e),f) === 0) continue;
      function image(v) {
        const coords = [0,1].map(i => sum(times(origin[i],v[2]),
          sum(times(difference(e[i],origin[i]),v[0]), times(difference(f[i],origin[i]),v[1]))));
        return [...coords,v[2]];
      }
      if (points.every(v => points.some(w => equalPoint(image(v),w)))) group.push(image);
    }
    assert.equal(group.length, p === 5 ? 4 : 2);
    const unseen = new Set(free.map(v => v.join(",")));
    let orbits = 0;
    for (const v of free) {
      if (!unseen.has(v.join(","))) continue;
      for (const map of group) unseen.delete(map(v).join(","));
      orbits++;
    }
    assert.equal(unseen.size,0);
    assert.equal(orbits,expected);
    console.log("q", q, "root", t, "group order", group.length, "orbits", orbits);
  }
}
for (const [p,f,n] of [[2,[1,1,1],0], [5,[0,1],0], [3,[1,0,1],4], [11,[0,1],11],
                       [2,[1,1,0,0,1],42], [19,[0,1],79], [5,[2,0,1],85]]) check(p,f,n);
