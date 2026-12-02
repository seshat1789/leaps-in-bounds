const fs=require('fs'),path=require('path');
const sibling=(rel)=>require(require('path').join(require('path').resolve(process.env.CENSUS_SIBLINGS||require('path').join(__dirname,'..')),rel));
const {setBracket,labels,colex}=sibling('forbidden-deletions/canonical.cjs');
const {enumerate,verifierForParent,pairs}=sibling('forbidden-deletions/extensions.cjs');
const {classify,decode,chambers,triples}=sibling('ten-point-order-types/pencil.cjs').algebra(10);
const old=colex(labels.slice(0,9),3),records=new Set();
async function main(){
const rows=require('readline').createInterface({input:fs.createReadStream(path.join(process.argv[2],'parents.jsonl')),crlfDelay:Infinity});
const fd=fs.openSync(path.join(process.argv[2],'classes.jsonl'),'w');let all=0,raw=0,markCount=0,chamberCount=0;
let parentCount=0;for await(const line of rows){parentCount++;
 const [w,pats]=JSON.parse(line), ok=new Set(pats),M=new Int8Array(1000);
 old.forEach(([a,b,c],i)=>setBracket(M,a,b,c,'-0+'.indexOf(w[i])-1));
 const check=verifierForParent(M);
 for(const s of enumerate(M)){
   all++;if(!ok.has(s.replace(/[+-]/g,'1')))continue;
   pairs.forEach(([a,b],i)=>setBracket(M,a,b,9,'-0+'.indexOf(s[i])-1));check();raw++;
   const word=w+s,arr=decode(word),{key,group}=classify(arr,true);
   if(records.has(key))continue;
   const marks=new Set(labels.map(i=>Math.min(...group.map(q=>q.perm[i])))).size;
   const {F,orbits}=chambers(arr,group);
   records.add(key);markCount+=marks;chamberCount+=orbits;fs.writeSync(fd,JSON.stringify({word,key,marks,g:group.length,F,orbits})+'\n');
 }
}
fs.closeSync(fd);console.log({parents:parentCount,all,raw,classes:records.size,markCount,chamberCount});
}
main().catch(e=>{console.error(e);process.exitCode=1;});
