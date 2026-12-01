"use strict";

const {entry,labels,combinations,colex} = require("./canonical.cjs");
const old = labels.slice(0,9);
const pairs = colex(old,2);
const quads = labels.map(p => combinations(labels.filter(j=>p!==j),4));

function pencilRows(matrix, pivot) {
  const values = new Map();
  // An old ray, or an arbitrarily small step to either side of one.
  for (const a of old) if (a !== pivot) {
    for (const direction of [1,-1]) {
      for (const b of [null,...old]) if (b !== a && b !== pivot) {
        for (const side of (b === null ? [1] : [1,-1])) {
          const row = old.map(j => direction*matrix[entry(pivot,j,a)]
            || (b === null ? 0 : side*matrix[entry(pivot,j,b)]));
          if (row.some(Boolean)) values.set(row.join(","),row);
        }
      }
    }
  }
  return [...values.values()];
}

function enumerate(matrix) {
  const rows = old.map(p => pencilRows(matrix,p));
  // One contraction has at most eight projective directions. Their oriented
  // rays and intervening sectors give at most 32 states, stored in a bit mask.
  const allowed = rows.map(states => {
    if (states.length > 32) throw Error("Pencil has too many states");
    const masks = old.map(()=>[0,0,0]);
    states.forEach((row,i)=>row.forEach((s,j)=>{masks[j][s+1] |= 1<<i;}));
    return masks;
  });
  const selected=[], suffixes=[];
  function search(remaining,domains) {
    if (!remaining.length) {
      const signs = pairs.map(([i,j])=>selected[i][j]);
      const encode = direction => signs.map(s=>"-0+"[1+direction*s]).join("");
      const word=encode(1);
      if (word < encode(-1)) suffixes.push(word);
      return;
    }
    const size = i => {
      let count=0;
      for (let bits=domains[i]; bits; bits &= bits-1) count++;
      return count;
    };
    const pivot=remaining.reduce((a,b)=>size(a)<=size(b)?a:b);
    const rest=remaining.filter(p=>p!==pivot);
    for (let bits=domains[pivot]; bits; bits &= bits-1) {
      const index=31-Math.clz32(bits & -bits);
      const row=rows[pivot][index], next=domains.slice();
      let compatible=true;
      for (const p of rest) {
        next[p] &= allowed[p][pivot][1-row[p]];
        if (!next[p]) { compatible=false; break; }
      }
      if (compatible) { selected[pivot]=row; search(rest,next); }
    }
  }
  search(old,rows.map(r=>r.length===32 ? -1 : (1<<r.length)-1));
  suffixes.sort();
  if (new Set(suffixes).size !== suffixes.length) throw Error("Duplicate oriented extension");
  return suffixes;
}

function checkContraction(matrix,pivot) {
  const sign=(a,b)=>matrix[entry(pivot,a,b)];
  for (const [a,b,c,d] of quads[pivot]) {
    const terms=[sign(a,b)*sign(c,d), -sign(a,c)*sign(b,d), sign(a,d)*sign(b,c)];
    if (terms.some(v=>v>0) !== terms.some(v=>v<0)) throw Error("Grassmann-Pluecker failure");
  }
}

function verifierForParent(matrix) {
  const encountered=old.map(()=>new Set());
  const supportQuads=combinations(labels,4);
  // Quadruples avoiding the new point have the same support for every suffix.
  const checkLines = sets => {
    for (const [a,b,c,d] of sets) {
      const zeroCount=Number(!matrix[entry(a,b,c)])+Number(!matrix[entry(a,b,d)])
        +Number(!matrix[entry(a,c,d)])+Number(!matrix[entry(b,c,d)]);
      if (zeroCount===2 || zeroCount===3) throw Error("Invalid rank-three line support");
    }
  };
  checkLines(supportQuads.filter(q=>q[3]!==9));
  const newQuads=supportQuads.filter(q=>q[3]===9);
  return () => {
    checkLines(newQuads);
    for (const p of old) {
      const row=old.map(j=>matrix[entry(p,j,9)]);
      if (!row.some(Boolean)) throw Error("Parallel or loop extension");
      const signature=row.join(",");
      if (!encountered[p].has(signature)) {
        checkContraction(matrix,p);
        encountered[p].add(signature);
      }
    }
    checkContraction(matrix,9);
  };
}

module.exports={enumerate,verifierForParent,pairs};
