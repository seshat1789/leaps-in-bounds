// Count Frobenius cycles of the normalized, labelled (root, point) pairs directly.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const targets = JSON.parse(fs.readFileSync(0,"utf8"));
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


function enumerate(p, modulus) {
  const {q, elements, add, mul, neg} = finiteField(p,modulus);
  const power = elements.map(a => {
    let v = 1;
    for (let i=0; i<p; i++) v=mul[v][a];
    return v;
  });
  const dot = (a,b) => a.reduce((s,x,i) => add[s][mul[x][b[i]]],0);
  const cross = (a,b) => a.map((_,i) => {
    const j=(i+1)%3, k=(i+2)%3;
    return add[mul[a[j]][b[k]]][neg[mul[a[k]][b[j]]]];
  });
  const points = [...elements.flatMap(x => elements.map(y => [x,y,1])),
                  ...elements.map(y => [1,y,0]),[0,1,0]];
  const keys = new Map();
  for (const t of elements.filter(x => mul[x][x]===add[x][1])) {
    const base = [[1,0,0],[0,1,0],[1,t,0],[t,1,0],[0,0,1],[1,0,1],[0,1,1],[1,t,1],[t,1,1]];
    const lines = base.flatMap((v,i) => base.slice(i+1).map(w => cross(v,w)));
    for (const v of points) {
      if (base.some(w => cross(v,w).every(x => x===0))) continue;
      const mask = lines.map(l => Number(dot(l,v)===0)).join("");
      if (Object.hasOwn(targets,mask)) keys.set([t,...v].join(","),targets[mask]);
    }
  }
  const seen = new Set(), result = {};
  for (const [k,row] of keys) {
    if (seen.has(k)) continue;
    let v=k, length=0;
    do {
      assert.equal(keys.get(v),row);
      assert(!seen.has(v));
      seen.add(v);
      length++;
      v=v.split(",").map(x => power[Number(x)]).join(",");
    } while (v!==k);
    const sizes = result[row] ??= {};
    sizes[length] = (sizes[length] ?? 0)+1;
  }
  return [q,result];
}
const fields = [[2,[1,1,1]], [3,[1,0,1]], [2,[1,1,0,0,1]], [5,[2,0,1]], [3,[2,1,0,0,1]]];
console.log(JSON.stringify(Object.fromEntries(fields.map(([p,f]) => enumerate(p,f)))));
