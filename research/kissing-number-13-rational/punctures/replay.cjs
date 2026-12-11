'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const {combinations, row, checkMaximum} = require('./vertices.cjs');

const source = fs.readFileSync(path.join(__dirname, '../1154.txt'));
assert.equal(crypto.createHash('sha256').update(source).digest('hex'),
  'e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41');
const vectors = source.toString().trim().split(/\r?\n/).map(line => line.split(/\s+/).map(Number));
const coords = Array.from({length: 12}, (_, i) => i);
const maskOf = values => values.reduce((m, value, i) => value ? m | (1 << i) : m, 0);
const size = Array(4096).fill(0);
for (let m = 1; m < 4096; m++) size[m] = size[m >> 1] + (m & 1);
const supports = [...new Set(vectors.filter(v => v[12] === 0).map(v => maskOf(v.slice(0, 12))))];
const rankCuts = [[1,2,9,10], [1,5,6,9], [1,6,7,8], [2,3,5,12], [3,4,6,7]];
const deletions = [
  new Set([142,417,533,834,1124,1304,2256,2600,3075]),
  new Set([197,402,550,777,1192,1616,2076,2400,3075])
];
for (const removed of deletions) {
  assert.equal(removed.size, 9);
  assert([...removed].every(block => supports.includes(block)));
}

assert.equal(vectors.length, 1154);
for (const [i, v] of vectors.entries()) {
  assert(v.length === 13 && v.every(x => Number.isSafeInteger(x) && Math.abs(x) <= 44));
  assert.equal(v.reduce((sum, x) => sum + x*x, 0), 1936);
  for (let j = 0; j < i; j++) assert(v.reduce((sum, x, k) => sum + x*vectors[j][k], 0) <= 968);
}
// Checks both pole rows, all sixteen sign rows per horizontal support,
// the 220 nine-set fractional covers, the two full-core rank inequalities
// and the original core maximum. This script belongs to the parent directory.
require('../core.cjs');

const submasks = Array.from({length: 4096}, (_, m) => {
  const grouped = Array.from({length: 13}, () => []);
  for (let s = m; ; s = (s - 1) & m) {
    grouped[size[s]].push(s);
    if (s === 0) return grouped;
  }
});
const all = submasks[4095];
for (const [a,b,c,d] of rankCuts) {
  for (const fourth of all[d]) {
    const contained = supports.filter(block => (block & fourth) === block);
    for (const third of submasks[fourth][c]) {
      const meetsThree = contained.filter(block => size[block & third] >= 3);
      for (const second of submasks[third][b]) {
        const meetsTwo = meetsThree.filter(block => size[block & second] >= 2);
        for (const first of submasks[second][a]) {
          const eligible = meetsTwo.filter(block => (block & first) !== 0);
          assert(eligible.length >= 2);
          for (const removed of deletions) assert(eligible.some(block => !removed.has(block)));
        }
      }
    }
  }
}
for (const s of all[4]) {
  if (supports.includes(s)) continue;
  for (const removed of deletions) {
    assert(supports.some(block => !removed.has(block) && size[block & s] === 3));
  }
}

const triples = require('./triples.json'), fours = require('./fours.json');
function signedKey(list) {
  const ordered = [...list].sort((a,b) => Math.abs(a) - Math.abs(b));
  return ordered.map(v => v * Math.sign(ordered[0])).join(',');
}
for (const height of [-22,22]) {
  const words = vectors.filter(v => v[12] === height && v.slice(0,12).every(x => Math.abs(x) === 11))
    .map(v => v.slice(0,12).map(x => x/11));
  assert.equal(words.length, 144);
  const masks = words.map(word => maskOf(word.map(x => x < 0)));
  const wordSet = new Set(masks);
  for (const m of masks) assert(wordSet.has(m ^ 4095));
  for (let signs = 0; signs < 4096; signs++) {
    const near = masks.filter(m => size[m ^ signs] <= 3);
    assert(near.length >= 2 || (near.length === 1 && near[0] === signs));
  }
  for (const [fixedCount, radius] of [[1,3], [5,5]]) {
    for (const fixed of all[fixedCount]) {
      const groups = new Map();
      for (const m of masks) {
        if (!groups.has(m & fixed)) groups.set(m & fixed, []);
        groups.get(m & fixed).push(m);
      }
      for (let signs = 0; signs < 4096; signs++) {
        const matches = groups.get(signs & fixed);
        assert(matches && matches.some(m => size[m ^ signs] <= radius));
        if (fixedCount === 5) assert(matches.length >= 2);
      }
    }
  }
  // Check that every table entry really is the claimed convex combination.
  for (const [table, count, scale, divisor] of [[triples,3,1n,1n], [fours,4,3n,4n]]) {
    for (const [key, [den, ...terms]] of Object.entries(table[height])) {
      const signed = key.split(',').map(Number);
      assert(signed.length === count && signedKey(signed) === key);
      assert(signed.every(v => Number.isInteger(v) && 1 <= Math.abs(v) && Math.abs(v) <= 12));
      assert.equal(new Set(signed.map(Math.abs)).size, count);
      assert(Number.isSafeInteger(den) && den > 0);
      for (const [i,w] of terms) assert(Number.isInteger(i) && words[i] && Number.isSafeInteger(w) && w > 0);
      assert.equal(terms.reduce((s,[,w]) => s + BigInt(w), 0n), BigInt(den));
      for (const j of coords) {
        const sum = terms.reduce((s,[i,w]) => s + BigInt(w) * BigInt(words[i][j]), 0n);
        const desired = signed.includes(j+1) ? 1n : signed.includes(-j-1) ? -1n : 0n;
        assert.equal(divisor * sum, scale * desired * BigInt(den));
      }
    }
  }
  let exceptional = 0;
  for (const subset of combinations(12,4)) for (let m = 0; m < 8; m++) {
    const signs = subset.map((i,k) => (i+1) * (k && (m & (1 << (k-1))) ? -1 : 1));
    for (const first of signs) {
      const others = signs.filter(x => x !== first);
      const good = (a,b) => Object.hasOwn(triples[height], signedKey([first,a,b]));
      if (combinations(3,2).some(([i,j]) => good(others[i],others[j]))) continue;
      exceptional++;
      assert(Object.hasOwn(fours[height], signedKey(signs)));
      for (const j of coords.filter(i => !subset.includes(i))) for (const fifth of [j+1,-j-1]) {
        assert(others.filter(x => good(x,fifth)).length >= 2);
      }
    }
  }
  assert.equal(exceptional, 120);
}

const ranked = (ranks, height, bound) => row(coords.map(i => Number(ranks.includes(i+1))), height, bound);
const outside = row([15,...Array(11).fill(0)],6,14);
const pole = row(Array(12).fill(0),2,1);
const nine = row(coords.map(i => i < 9 ? 4 : 0),0,9);
const near = row(coords.map(i => i < 3 ? -1 : 1),2,2);
const five = row(coords.map(i => i < 5 ? 1 : -1),2,2);
const fullRanks = [ranked([1,3,4,12],0,1), ranked([1,2,7,10],0,1)];
const capAtDeletedMiddle = row(Array(12).fill(2),4,7);
checkMaximum('middle exceptional', [outside,pole,nine,capAtDeletedMiddle,five,...fullRanks], '125/128');

const fixedOne = row(coords.map(i => i >= 1 && i <= 3 ? -1 : 1),2,2);
const fixedFive = row(coords.map(i => i >= 5 && i <= 9 ? -1 : 1),2,2);
checkMaximum('horizontal', [outside,pole,fixedOne,fixedFive,...rankCuts.map(r => ranked(r,0,1))],
  '251/252', (point, den) => point.every((x,i) => 2n*x === (i < 4 ? den : 0n)));
const isPole = (point, den) => point.every((x,i) => x === (i === 12 ? den : 0n));
for (const exceptional of [false,true]) {
  const branch = exceptional ? [ranked([1,3,5],2,2), row(coords.map(i => i < 4 ? 3 : 0),8,8)]
    : [ranked([1,3,4],2,2)];
  checkMaximum('pole ' + (exceptional ? 'exceptional' : 'regular'),
    [outside,...branch,nine,near,five,...fullRanks], '3109/3136', isPole);
}
