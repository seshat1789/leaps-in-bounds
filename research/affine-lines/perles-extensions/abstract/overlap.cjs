const fs=require('fs'),path=require('path'),rl=require('readline');
const A=require('./pencil.cjs').algebra(10),types=fs.readFileSync(path.join(__dirname,'types.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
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
  if(want.has(key)){if(+m!==want.get(key).marks)throw Error('mark discrepancy');old.push(key);}
 }
 if(new Set(old).size!==old.length||total!==420713)throw Error('Unexpected exclusion stream');
 old.sort();fs.writeFileSync(path.join(__dirname,'overlap.json'),JSON.stringify({examined:total,signedComparisons:tested,old,marks:old.reduce((s,k)=>s+want.get(k).marks,0),chamberOrbits:old.reduce((s,k)=>s+want.get(k).orbits,0)},null,2));
 console.log(total,tested,old.length);
})();
