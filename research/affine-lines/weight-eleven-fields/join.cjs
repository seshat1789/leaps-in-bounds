const fs=require('fs'),path=require('path'),crypto=require('crypto');
const [words,dir,perles,pencil,output]=process.argv.slice(2);
const A=require(pencil).algebra(10);
const read=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const rows=read(path.join(dir,'classes.jsonl'));
const cls=new Map(rows.map(r=>[r.key,r]));
const fields=new Map();
function add(key,field){if(!cls.has(key)||fields.has(key))throw Error('Missing or duplicated key '+key);fields.set(key,field);}
for(const w of read(words)){
 if(A.classify(A.decode(w.word),false).key!==w.key)throw Error('Different witness key');
 add(w.key,w.field==='rational'?'rational':'irrationalOutsidePerles');
}
for(const k of JSON.parse(fs.readFileSync(perles)).real_keys)if(cls.has(k))add(k,'irrationalPerles');
for(const r of JSON.parse(fs.readFileSync(path.join(dir,'joins.json'))).categories.historic)add(r.key,'nonreal');
if(rows.length!==3212||fields.size!==rows.length)throw Error('Incomplete field partition');
const stats={},ref=JSON.parse(fs.readFileSync(path.join(__dirname,'reference.json')));
for(const k of [...new Set(fields.values())].sort()){
 const part=rows.filter(r=>fields.get(r.key)===k).sort((a,b)=>a.key.localeCompare(b.key));
 stats[k]={classes:part.length,markings:part.reduce((s,r)=>s+r.marks,0),chamberOrbits:part.reduce((s,r)=>s+r.orbits,0),sha256:crypto.createHash('sha256').update(part.map(r=>[r.key,r.g,r.marks,r.F,r.orbits].join(' ')+'\n').join('')).digest('hex')};
}
if(JSON.stringify(stats)!==JSON.stringify(ref))throw Error('Different partition summary or signed class digest');
if(output)fs.writeFileSync(output,rows.map(r=>JSON.stringify({...r,field:fields.get(r.key)})).join('\n')+'\n');
console.log(JSON.stringify(stats,null,2));
