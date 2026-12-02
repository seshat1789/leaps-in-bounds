const fs=require('fs'),path=require('path'),A=require(path.resolve(process.argv[4])).algebra(10);
const input=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/).map(JSON.parse);
const out=input.map(r=>{
 const d=Array(10).fill(0);
 A.triples.forEach((tri,i)=>{if(r.word[i]==='0')for(const v of tri)d[v]++});
 let indices=Array.from({length:10},(_,i)=>i);
 if(r.g>1){let g=A.classify(A.decode(r.word),true);if(g.key!==r.key||g.g!==r.g)throw Error('class mismatch');indices=indices.filter(i=>g.group.every(g=>g.perm[i]>=i));}
 if(indices.length!==r.marks)throw Error('label orbit mismatch');
 return [r.key,indices.map(i=>d[i])];
});fs.writeFileSync(process.argv[3],JSON.stringify(Object.fromEntries(out)));

