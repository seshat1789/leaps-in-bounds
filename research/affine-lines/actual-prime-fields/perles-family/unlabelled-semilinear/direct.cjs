// Enumerate PGL orbits, then trace Frobenius cycles on their unmarked signatures.
// Read the 21 pinned MMIB row words via stdin (provided by count.py --direct).
const fs = require("node:fs");
const assert = require("node:assert/strict");
const rows = new Map(JSON.parse(fs.readFileSync(0, "utf8")));


const multipleDeletions = new Set([3680,4600,4942,6797]);
const triples = [];
const pairs = [];
for (let k = 0; k < 10; k++) {
  for (let j = 0; j < k; j++) {
    for (let i = 0; i < j; i++) triples.push([i, j, k]);
  }
}
for (let j = 0; j < 9; j++) {
  for (let i = 0; i < j; i++) pairs.push([i, j]);
}

const key = (indices) => indices.slice().sort((a, b) => a - b).join(",");
function collinearTriples(word) {
  return new Set(triples.filter((tri, i) => word[i] === "0").map(key));
}
const reference = collinearTriples(rows.get(3671));
const chartToReference = [0, 3, 2, 1, 4, 5, 8, 7, 6];
function chartTriple(i, j, k) {
  return reference.has(key([i, j, k].map(v => chartToReference[v])));
}

function targetMasks() {
  const targets = new Map();
  for (const [index, word] of rows) {
    const zeros = collinearTriples(word);
    for (let deleted = 0; deleted < 10; deleted++) {
      const assigned = [];
      const used = new Set([deleted]);
      function extend() {
        const i = assigned.length;
        if (i === 9) {
          const mask = pairs.map(([a, b]) =>
            Number(zeros.has(key([assigned[a], assigned[b], deleted])))).join("");
          assert(!targets.has(mask) || targets.get(mask) === index);
          targets.set(mask, index);
          return;
        }
        for (let v = 0; v < 10; v++) {
          if (used.has(v)) continue;
          if (pairs.some(([a, b]) => b < i &&
              chartTriple(a, b, i) !== zeros.has(key([assigned[a], assigned[b], v])))) continue;
          assigned.push(v);
          used.add(v);
          extend();
          used.delete(v);
          assigned.pop();
        }
      }
      extend();
    }
  }
  return targets;
}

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

function enumerate(p, modulus, targets) {
  const {q, elements, add, mul, neg} = finiteField(p, modulus);
  function cross(a, b) {
    return a.map((_, i) => {
      const j = (i+1) % 3, k = (i+2) % 3;
      return add[mul[a[j]][b[k]]][neg[mul[a[k]][b[j]]]];
    });
  }
  function dot(a, b) {
    return a.reduce((s, x, i) => add[s][mul[x][b[i]]], 0);
  }
  const plane = [...elements.flatMap(x => elements.map(y => [x, y, 1])),
                 ...elements.map(y => [1, y, 0]), [0, 1, 0]];
  const degree = modulus.length - 1;
  const inv = elements.map(a => mul[a].indexOf(1));
  const norm = a => a.map(c => mul[inv[a[2] || a[0] || a[1]]][c]);
  const keyOf = x => x.join(",");
  const roots = elements.filter(a => mul[a][a] === add[a][1]);
  assert(roots.length > 0);
  const base = t => [[1,0,0],[0,1,0],[1,t,0],[t,1,0],[0,0,1],[1,0,1],[0,1,1],[1,t,1],[t,1,1]];
  const points = base(roots[0]);
  const baseKeys = new Set(points.map(x => keyOf(norm(x))));
  const lines = pairs.map(([i,j]) => cross(points[i],points[j]));
  const power = elements.map(x => Array.from({length:p}).reduce(s => mul[s][x],1));
  const frob = x => x.map(c => power[c]);

  // Both charts have the same unique four-point horizon. Images of the
  // affine origin and two unit points determine every horizon-preserving map.
  function transports(source) {
    const maps = [];
    for (const o of points.slice(4)) for (const e of points.slice(4)) for (const f of points.slice(4)) {
      if (!dot(cross(o,e),f)) continue;
      const matrix = [0,1].map(i => [add[e[i]][neg[o[i]]],add[f[i]][neg[o[i]]],o[i]]);
      const image = x => norm([dot(matrix[0],x),dot(matrix[1],x),x[2]]);
      if (source.every(x => baseKeys.has(keyOf(image(x))))) maps.push(image);
    }
    assert.equal(maps.length,p === 5 ? 4 : 2);
    return maps;
  }
  for (const t of roots) transports(base(t)); // All root charts are covered.
  const stabilizer = transports(points);
  const returnToChart = transports(points.map(frob))[0];
  const canonical = x => stabilizer.map(g => keyOf(g(x))).sort()[0];
  const marked = new Map();
  for (const x of plane) {
    if (baseKeys.has(keyOf(x))) continue;
    const mask = lines.map(l => Number(!dot(l,x))).join("");
    const row = targets.get(mask);
    assert(rows.has(row));
    const k = canonical(x);
    if (marked.has(k)) assert.equal(marked.get(k),row);
    else marked.set(k,row);
  }
  // With nonunique Perles deletions, directly identify ten-point sets.
  // Cramer's coordinates relative to the first three points of each
  // ordered frame, divided coordinatewise by those of the fourth, send
  // that frame to the three axes and (1:1:1).
  function fullSignature(points10) {
    let best;
    for (const a of points10) for (const b of points10) for (const c of points10) {
      const axes = [cross(b,c),cross(c,a),cross(a,b)];
      if (!dot(axes[0],a)) continue;
      const coords = points10.map(x => axes.map(l => dot(l,x)));
      for (const fourth of coords) {
        if (fourth.includes(0)) continue;
        const key = coords.map(v => keyOf(norm(v.map((x,i) => mul[x][inv[fourth[i]]])))).sort().join(";");
        if (best === undefined || key < best) best = key;
      }
    }
    assert(best);
    return best;
  }
  const parse = k => k.split(",").map(Number);
  const signatures = new Map();
  const next = new Map();
  const orbitRows = new Map();
  function unmarked(k) {
    if (!multipleDeletions.has(marked.get(k))) return k;
    if (!signatures.has(k)) signatures.set(k,fullSignature([...points,parse(k)]));
    return signatures.get(k);
  }
  for (const [k,row] of marked) {
    const f = canonical(returnToChart(frob(parse(k))));
    assert.equal(marked.get(f),row);
    const src = unmarked(k), dest = unmarked(f);
    if (next.has(src)) {
      assert.equal(next.get(src),dest);
      assert.equal(orbitRows.get(src),row);
    }
    next.set(src,dest);
    orbitRows.set(src,row);
  }
  assert.equal(new Set(next.values()).size,next.size);
  const seen = new Set();
  const counts = Object.fromEntries([...rows.keys()].map(row => [row,0]));
  const linear = {...counts};
  const spectrum = Object.fromEntries([...rows.keys()].map(row => [row,{}]));
  for (const row of orbitRows.values()) linear[row]++;
  for (const [k,row] of orbitRows) {
    if (seen.has(k)) continue;
    let x = k, length = 0;
    do {
      assert.equal(orbitRows.get(x),row);
      assert(!seen.has(x));
      seen.add(x);
      length++;
      x = next.get(x);
    } while (x !== k);
    assert.equal(degree % length,0);
    counts[row]++;
    spectrum[row][length] = (spectrum[row][length] ?? 0)+1;
  }
  return {p,degree,q,linear,semilinear:counts,spectrum};
}
const fields = [[2,[1,1,1]], [5,[0,1]], [3,[1,0,1]], [11,[0,1]], [2,[1,1,0,0,1]],
                [19,[0,1]], [5,[2,0,1]], [7,[1,0,1]], [2,[1,1,0,0,0,0,1]],
                [3,[2,1,0,0,1]], [11,[1,0,1]], [5,[1,1,0,1]]];
if (process.argv.includes("--extended")) fields.push([5,[2,0,0,0,1]]);
const targets = targetMasks();
console.log(JSON.stringify(fields.map(([p,f]) => enumerate(p,f,targets)),null,2));
