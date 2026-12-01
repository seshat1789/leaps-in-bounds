"use strict";

const fs=require("node:fs");
const crypto=require("node:crypto");
const {setBracket,labels,colex,projectiveClass}=require("./canonical.cjs");
const {enumerate,verifierForParent,pairs}=require("./extensions.cjs");
const expected=require("./expected.json");

const parents=fs.readFileSync(0,"ascii").trim().split(/\s+/);
const firstRow=new Map(), uniform=new Set();
const signedSuffixHash=crypto.createHash("sha256");
const partitionHash=crypto.createHash("sha256");
const oldTriples=colex(labels.slice(0,9),3);
let rows=0, nonuniformRows=0, nonuniformMarkings=0, uniformMarkings=0;
for (const parent of parents) {
  const matrix=new Int8Array(1000);
  oldTriples.forEach(([a,b,c],i)=>setBracket(matrix,a,b,c,"-0+".indexOf(parent[i])-1));
  const verify=verifierForParent(matrix);
  const suffixes=enumerate(matrix);
  signedSuffixHash.update(suffixes.join("\n")+"\n");
  for (const suffix of suffixes) {
    pairs.forEach(([a,b],i)=>setBracket(matrix,a,b,9,"-0+".indexOf(suffix[i])-1));
    verify();
    rows++;
    const {key,markingOrbits}=projectiveClass(matrix);
    if (!parent.includes("0") && !suffix.includes("0")) {
      if (!uniform.has(key)) uniformMarkings+=markingOrbits;
      uniform.add(key);
    } else {
      if (!firstRow.has(key)) {
        firstRow.set(key,nonuniformRows);
        nonuniformMarkings+=markingOrbits;
      }
      const encoded=Buffer.alloc(4);
      encoded.writeUInt32LE(firstRow.get(key));
      partitionHash.update(encoded);
      nonuniformRows++;
    }
  }
}
const result={
  parents:parents.length,
  simpleExtensions:rows,
  nonuniformExtensions:nonuniformRows,
  nonuniformProjectiveClasses:firstRow.size,
  uniformProjectiveClasses:uniform.size,
  nonuniformMarkingOrbits:nonuniformMarkings,
  uniformMarkingOrbits:uniformMarkings,
  suffixStreamSha256:signedSuffixHash.digest("hex"),
  firstOccurrenceUint32LESha256:partitionHash.digest("hex"),
  affineUpperBound:1 + 10*(95052532 - 312356 - firstRow.size) - 8 + 3111341
};
for (const [field,value] of Object.entries(expected)) {
  if (result[field]!==value) throw Error(field+": expected "+value+", obtained "+result[field]);
}
console.log(JSON.stringify(result,null,2));
