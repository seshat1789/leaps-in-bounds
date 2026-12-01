const fs=require('fs'),path=require('path'),rl=require('readline');
const A=require('../../perles-extensions/abstract/pencil.cjs').algebra(10),B=require('../../perles-extensions/abstract/frame.cjs');
const types=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(line=>{
 const r=JSON.parse(line),m=A.decode(r.word),{key,g,group}=A.classify(m,true);
 const f=B.decode(r.word),[frame,marks]=B.canonical(f,B.frameData(f)),{F,orbits}=A.chambers(m,group);
 if(marks!==r.markingOrbits)throw Error('Mark mismatch');
 return {word:r.word,sourceKey:r.key,key,frame:frame.toString('hex'),marks,F,orbits,g};
});
if(new Set(types.map(r=>r.key)).size!==29 || new Set(types.map(r=>r.frame)).size!==29)throw Error('Partition mismatch');
fs.writeFileSync(path.join(__dirname,'chamber-control.txt'),types.map(r=>[r.word,r.g,r.F,r.orbits].join(' ')).join('\n')+'\n');
function invariant(s){
 const flats=new Map();
 for(let j=0;j<A.triples.length;j++)if(s[j]==='0'){
  const [a,b,c]=A.triples[j],mask=(1<<a)|(1<<b)|(1<<c);
  for(const [p,q] of [[a,b],[a,c],[b,c]]){const code=p*10+q;flats.set(code,(flats.get(code)||0)|mask);}
 }
 const lens=Array.from({length:10},()=>[]);
 for(const m of new Set(flats.values())){const labels=Array.from({length:10},(_,i)=>i).filter(i=>m>>i&1);for(const i of labels)lens[i].push(labels.length);}
 return lens.map(s=>s.sort().join('')).sort().join('/');
}
(async()=>{
 const signatures=new Set(types.map(s=>invariant(s.word))),want=new Map(types.map(t=>[t.key,t]));
 const old=[];let total=0,tested=0;
 for await(const row of rl.createInterface({input:fs.createReadStream(process.argv[2])})){
  const [word,m]=row.split(' ');total++;
  if(!signatures.has(invariant(word)))continue;
  tested++;const {key}=A.classify(A.decode(word),false);
  if(want.has(key)){const f=B.decode(word),[fk,fm]=B.canonical(f,B.frameData(f));if(fk.toString('hex')!==want.get(key).frame||fm!==+m||+m!==want.get(key).marks)throw Error('mark discrepancy');old.push(key);}
 }
 if(new Set(old).size!==old.length||total!==420713)throw Error('Unexpected exclusion stream');
 const fresh=types.filter(r=>!old.includes(r.key)),prior=types.filter(r=>old.includes(r.key));
 function sums(rows){return {projective:rows.length,markings:rows.reduce((s,r)=>s+r.marks,0),chamberOrbits:rows.reduce((s,r)=>s+r.orbits,0)};}
 const out={historicalRows:total,signedComparisons:tested,all:sums(types),old:sums(prior),new:sums(fresh),newRows:fresh,matchedSourceKeys:prior.map(r=>r.sourceKey).sort()};
 fs.writeFileSync(path.join(__dirname,'reference.json'),JSON.stringify(out,null,2)+'\n');console.log(out.all,out.old,out.new);
})();
