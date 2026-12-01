const fs=require('fs'),path=require('path');
const [frames,samples,realFile,nonrealFile,abstractFile,perlesFile,joinFile,controls]=process.argv.slice(2);
const frame=require(path.resolve(frames));
const read=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).map(x=>JSON.parse(x));
function key(word){const chi=frame.decode(word);const [b,m]=frame.canonical(chi,frame.frameData(chi));return [b.toString('hex'),m];}
const seen=new Set(),field=new Map();
for(const row of read(samples)){
 const k=key(row.word)[0];
 if(field.has(k)&&field.get(k)!==row.rational)throw Error('Conflicting field certificates');
 field.set(k,row.rational);
}
const known=new Set(read(perlesFile).map(r=>key(r.word)[0]));
const real=read(realFile),bad=read(nonrealFile),abs=read(abstractFile);
const records=new Map(abs.map(r=>[key(r.word)[0],r]));
const joined=JSON.parse(fs.readFileSync(joinFile)).categories;
const historic=new Set(joined.historic.map(r=>key(r.word)[0]));
const stats={};
function add(name,r){const v=stats[name]??=[0,0,0];v[0]++;v[1]+=r.marks;v[2]+=r.orbits;}
for(const [rows,positive] of [[real,true],[bad,false]]){
 for(const r of rows){
  const [k,m]=key(r.word),a=records.get(k);
  if(!a||seen.has(k)||m!==r.marks||field.has(k)!==positive||historic.has(k)===positive)throw Error('Class split disagreement');
  if(['g','F','orbits','marks'].some(x=>a[x]!==r[x]))throw Error('Symmetry disagreement');
  seen.add(k);
  if(!positive){add('nonreal',r);continue;}
  if(field.get(k)!==r.rational||known.has(k)!==!!r.perlesDeletions.length)throw Error('Field disagreement');
  add(r.rational?'rational':'irrational',r);
  if(!r.rational&&!known.has(k))add('additional',r);
 }
}
if(records.size!==118||seen.size!==118||field.size!==91||historic.size!==27)throw Error('Wrong coverage');
fs.writeFileSync(controls,abs.map(r=>[r.word,r.g,r.F,r.orbits].join(' ')+'\n').join(''));
console.log(JSON.stringify(stats));
