const fs=require('node:fs'),path=require('node:path');
const A=require('./pencil.cjs').algebra(10);
const [words,cubics,perles,output]=process.argv.slice(2);
const data=JSON.parse(fs.readFileSync(words)), minimum=new Map(), types=new Map();
function inspect(word){
  const m=A.decode(word),{key,group}=A.classify(m,true);
  const marks=new Set(Array.from({length:10},(_,i)=>Math.min(...group.map(a=>a.perm[i])))).size;
  return {key,marks,orbits:A.chambers(m,group).orbits};
}
for(const r of data.dense){
  const type=inspect(r.word);
  minimum.set(type.key,Math.min(minimum.get(type.key)||Infinity,r.degree));
  types.set(type.key,type);
}
if(minimum.size!==91)throw Error('Dense witness families changed');
const perlesKeys=new Set();
for(const row of JSON.parse(fs.readFileSync(perles))){
  if(inspect(row.word).key!==row.key)throw Error('Perles mismatch');
  perlesKeys.add(row.key);
}
if(perlesKeys.size!==111)throw Error('Perles coverage');
const cubes=JSON.parse(fs.readFileSync(cubics));
for(const r of cubes){
  if(minimum.get(r.key)!==3)throw Error('Lower degree root with same key');
  for(const root of r.roots){
    const t=inspect(root.word);
    if(t.key!==r.key||t.marks!==r.marks||t.orbits!==r.chamberOrbits)throw Error('Cubic root mismatch');
  }
}
for(const r of data.long){
  if(r.field==='nonreal')continue;
  const type=inspect(r.word);
  if(minimum.has(type.key)||r.field==='quadratic'&&!perlesKeys.has(type.key))throw Error('Long-flat overlap or field mismatch');
  minimum.set(type.key,r.field==='quadratic'?2:1);types.set(type.key,type);
}
const dense=[[0,0,0],[0,0,0],[0,0,0]];
for(const [key,d] of minimum){const t=types.get(key),row=dense[d-1];row[0]++;row[1]+=t.marks;row[2]+=t.orbits;}
fs.writeFileSync(output,JSON.stringify({dense,perles:perlesKeys.size,cubic:cubes.map(r=>r.key)},null,2)+'\n');
