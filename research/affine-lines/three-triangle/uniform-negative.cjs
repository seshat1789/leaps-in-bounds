const fs=require('fs'),path=require('path'),{canon}=require('./key.cjs'),{decode,triples}=require('./canonical.cjs');
const dir=process.env.TRIANGLE_CACHE||__dirname;
const seeds=JSON.parse(fs.readFileSync(path.join(dir,'triangles.json'),'utf8'));
const records=fs.readFileSync(path.join(dir,'seed-negative.bin')),bad=new Map();
for(let j=0;j<records.length;j+=25)bad.set(records.toString('latin1',j,j+24),records[j+24]);
let raw=0;const old=bad.size;
for(const {chi,triangles:ts} of seeds){
 for(let a=0;a<ts.length;a++)for(let b=0;b<a;b++)for(let c=0;c<b;c++){
  const z=[ts[a],ts[b],ts[c]],lines=z.map(j=>triples[j]),degree=Array(10).fill(0);
  for(const t of lines)for(const p of t)degree[p]++;
  if(degree.filter(x=>x===2).length!==3||degree.filter(x=>x===1).length!==3)continue;
  if(lines.some((t,i)=>lines.slice(0,i).some(u=>u.filter(p=>t.includes(p)).length!==1)))continue;
  const w=[...chi];for(const j of z)w[j]='0';
  const [k,m,g]=canon(decode(w.join('')),lines);raw++;bad.set(k,m*16+g);
 }
}
const data=Buffer.alloc(bad.size*25);let j=0;
for(const [k,v] of [...bad].sort((a,b)=>a[0]<b[0]?-1:1)){data.write(k,j,24,'latin1');data[j+24]=v;j+=25}
fs.writeFileSync(path.join(dir,'forbidden.bin'),data);console.log({seedCount:seeds.length,raw,seedDeletion:old,total:bad.size});
