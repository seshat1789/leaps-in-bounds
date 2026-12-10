// Enumerate a finite projective plane independently of the secant intersection formula.
// Run with Node.js. The output maps field order to counts by zero-based catalogue row.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const input = process.argv[2] === "-" ? 0 : path.join(__dirname, "rows.json");
const rows = new Map(JSON.parse(fs.readFileSync(input, "utf8")));

const countOrbits = process.argv.includes("--orbits");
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
  let previous;
  for (const t of elements.filter(a => mul[a][a] === add[a][1])) {
    const points = [[1,0,0],[0,1,0],[1,t,0],[t,1,0],[0,0,1],[1,0,1],[0,1,1],[1,t,1],[t,1,1]];
    const lines = pairs.map(([i, j]) => cross(points[i], points[j]));
    for (let k = 2; k < 9; k++) {
      pairs.forEach(([i, j], h) => {
        if (j < k) assert.equal(dot(lines[h], points[k]) === 0, chartTriple(i, j, k));
      });
    }
    const maps = [];
    if (countOrbits) {
      // Images of an affine frame determine a projectivity preserving the fixed horizon.
      const affine = points.slice(4);
      for (const o of affine) for (const e of affine) for (const f of affine) {
        if (dot(cross(o,e),f) === 0) continue;
        const matrix = [0,1].map(i => [add[e[i]][neg[o[i]]], add[f[i]][neg[o[i]]], o[i]]);
        function image(x) {
          return [dot(matrix[0],x),dot(matrix[1],x),x[2]];
        }
        if (points.every(x => points.some(y => cross(image(x),y).every(c => c===0)))) maps.push(image);
      }
      assert.equal(maps.length, p === 5 ? 4 : 2);
    }
    const seen = new Set();
    const counts = {};
    for (const point of plane) {
      if (countOrbits && seen.has(point.join(","))) continue;
      if (points.some(v => cross(v, point).every(x => x === 0))) continue;
      const mask = lines.map(line => Number(dot(line, point) === 0)).join("");
      const index = targets.get(mask) ?? "other";
      if (countOrbits) {
        assert.notEqual(index,"other","Provide all 21 source rows for the orbit check.");
        for (const f of maps) {
          const image = f(point);
          const scale = mul[image[2] || image[0] || image[1]].indexOf(1);
          seen.add(image.map(c => mul[scale][c]).join(","));
        }
      }
      if (countOrbits && multipleDeletions.has(index)) counts[index] = 1;
      else counts[index] = (counts[index] ?? 0) + 1;
    }
    if (previous) assert.deepEqual(counts, previous);
    previous = counts;
  }
  assert(previous);
  return [q, previous];
}

const fields = [[2,[1,1,1]], [5,[0,1]], [3,[1,0,1]], [11,[0,1]], [2,[1,1,0,0,1]],
                [19,[0,1]], [5,[2,0,1]]];
const targets = targetMasks();
const results = Object.fromEntries(fields.map(([p, f]) => enumerate(p, f, targets)));
console.log(JSON.stringify(results, null, 2));
