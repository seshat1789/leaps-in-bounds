const fs=require("fs"),path=require("path");
const {setBracket,labels,colex,projectiveClass}=require("../forbidden-deletions/canonical.cjs");
const {enumerate,verifierForParent,pairs}=require("../forbidden-deletions/extensions.cjs");
const dir=__dirname, parents=fs.readFileSync(path.join(dir,"rigid.jsonl"),"ascii").trim().split(/\r?\n/).map(JSON.parse);
const results=[],unique=new Map();
for(const p of parents) {
 const m=new Int8Array(1000);
 colex(labels.slice(0,9),3).forEach(([a,b,c],i)=>setBracket(m,a,b,c,"-0+".indexOf(p.word[i])-1));
 const all=enumerate(m),actual=new Set(p.real),check=verifierForParent(m),miss=[];
 if(!p.real.every(s=>all.includes(s)))throw Error("Geometric suffix absent");
 for(const s of all) {
   pairs.forEach(([a,b],i)=>setBracket(m,a,b,9,"-0+".indexOf(s[i])-1));check();
   if(actual.has(s))continue;
   const {key,markingOrbits}=projectiveClass(m);miss.push(s);
   if(!unique.has(key))unique.set(key,{word:p.word+s,markingOrbits,key:Buffer.from(key,"latin1").toString("hex")});
 }
 results.push({id:p.idx,total:all.length,real:actual.size,impossible:miss.length});
}
fs.writeFileSync(path.join(dir,"impossible.jsonl"),[...unique.values()].map(x=>JSON.stringify(x)).join("\n")+"\n");
const report={results,classes:unique.size,marks:[...unique.values()].reduce((s,r)=>s+r.markingOrbits,0)};
fs.writeFileSync(path.join(dir,"reference.json"),JSON.stringify(report,null,2));console.log(report);

