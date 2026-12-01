"use strict";

const labels = Array.from({ length: 10 }, (_, i) => i);

function combinations(items, length) {
  if (length === 0) return [[]];
  const result = [];
  for (let i = 0; i <= items.length - length; i++) {
    for (const tail of combinations(items.slice(i + 1), length - 1)) {
      result.push([items[i], ...tail]);
    }
  }
  return result;
}

function permutations(items) {
  if (items.length < 2) return [items];
  return items.flatMap((first, i) =>
    permutations(items.filter((_, j) => i !== j)).map(tail => [first, ...tail]));
}

function entry(a, b, c) {
  return 100 * a + 10 * b + c;
}

function setBracket(matrix, a, b, c, sign) {
  matrix[entry(a,b,c)] = matrix[entry(b,c,a)] = matrix[entry(c,a,b)] = sign;
  matrix[entry(b,a,c)] = matrix[entry(c,b,a)] = matrix[entry(a,c,b)] = -sign;
}

function colex(items, length) {
  return combinations(items, length).sort((a,b) => {
    for (let i = length - 1; i >= 0; i--) if (a[i] !== b[i]) return a[i] - b[i];
    return 0;
  });
}

// Precomputed index lists apply to positions in any ordered ten-label tuple.
const triples = colex(labels, 3);
const frames = colex(labels, 4);

function incidenceColors(matrix) {
  const signatures = labels.map(a => {
    const counts = [];
    for (const b of labels) if (b !== a) {
      counts.push(labels.filter(c => c !== a && c !== b && matrix[entry(a,b,c)] === 0).length);
    }
    return counts.sort((u,v) => u-v).join(",");
  });
  const distinct = [...new Set(signatures)].sort();
  return signatures.map(s => distinct.indexOf(s));
}

function normalizedKey(matrix, order) {
  const bracket = (a,b,c) => matrix[entry(a,b,c)];
  const flips = [];
  let frame;
  for (const positions of frames) {
    const candidate = positions.map(i => order[i]);
    const minors = candidate.map((_, i) => bracket(...candidate.filter((_, j) => i !== j)));
    if (minors.includes(0)) continue;
    const product = minors.reduce((a,b) => a*b);
    candidate.forEach((v,i) => { flips[v] = product * minors[i]; });
    frame = candidate;
    break;
  }
  if (!frame) throw Error("No projective frame");
  for (const v of order) if (!flips[v]) {
    for (let j = 1; j < 4 && !flips[v]; j++) {
      for (let i = 0; i < j && !flips[v]; i++) {
        const a = frame[i], b = frame[j];
        flips[v] = bracket(a,b,v) * flips[a] * flips[b];
      }
    }
    if (!flips[v]) throw Error("No normalizing bracket");
  }
  // Nine ternary digits fit in one UTF-16 code unit. Equality is exact.
  const chunks = [];
  let block = 0, used = 0;
  for (const [i,j,k] of triples) {
    const a=order[i], b=order[j], c=order[k];
    block = 3*block + 1 + bracket(a,b,c)*flips[a]*flips[b]*flips[c];
    if (++used === 9) { chunks.push(block); block=0; used=0; }
  }
  if (used) chunks.push(block);
  return String.fromCharCode(...chunks);
}

function visitMarkedOrders(matrix, mark, colors, accept) {
  const others = labels.filter(v => v !== mark);
  const pivot = (a,b) => matrix[entry(mark,a,b)];
  const reference = others[0];
  const transverse = others.find(v => pivot(reference,v));
  const signs = [];
  for (const v of others) {
    signs[v] = pivot(reference,v) || pivot(v,transverse)*pivot(reference,transverse);
  }
  others.sort((a,b) => -pivot(a,b)*signs[a]*signs[b]);
  const groups = [];
  for (const v of others) {
    if (!groups.length || pivot(groups.at(-1)[0],v)) groups.push([]);
    groups.at(-1).push(v);
  }
  // Size and color signatures prune equivalent searches without assuming a
  // geometric order inside a group of coincident directions.
  const sig = groups.map(g => String.fromCharCode(65+g.length,...g.map(i=>65+colors[i]).sort()));
  let minimum = null, layouts = [];
  for (const step of [1,-1]) for (let start=0; start<groups.length; start++) {
    const ids = groups.map((_,i)=>(start + i*step + groups.length) % groups.length);
    const word = ids.map(i => sig[i]).join("/");
    if (minimum === null || word < minimum) { minimum=word; layouts=[]; }
    if (word === minimum) layouts.push(ids);
  }
  const options = groups.map(g => permutations(g).filter(p =>
    p.every((v,i) => i === 0 || colors[p[i-1]] <= colors[v])));
  function visit(layout, position, order) {
    if (position === layout.length) {
      const current = normalizedKey(matrix,order);
      accept(current,order);
      return;
    }
    for (const group of options[layout[position]]) visit(layout,position+1,order.concat(group));
  }
  for (const layout of layouts) visit(layout,0,[mark]);
}

function projectiveClass(matrix) {
  const colors = incidenceColors(matrix), counts = new Map();
  for (const color of colors) counts.set(color,1+(counts.get(color)||0));
  const chosen = [...counts].sort((a,b)=>a[1]-b[1] || a[0]-b[0])[0][0];
  let best = null, reference = null, links = null;
  function root(i) {
    while (links[i] !== i) i=links[i];
    return i;
  }
  function accept(current,order) {
    if (best === null || current < best) {
      best=current;
      reference=order;
      links=labels.slice();
    } else if (current === best) {
      // Both orders give the same normalized chirotope. Their positionwise
      // correspondence realizes a projective symmetry of the original labels.
      for (let i=0; i<labels.length; i++) links[root(order[i])]=root(reference[i]);
    }
  }
  for (const mark of labels) if (colors[mark] === chosen) {
    visitMarkedOrders(matrix,mark,colors,accept);
  }
  return {key:best, markingOrbits:new Set(labels.map(root)).size};
}

module.exports={entry,setBracket,labels,combinations,colex,projectiveClass};
