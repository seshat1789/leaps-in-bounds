const fs=require("fs"),path=require("path");
const {algebra}=require("../ten-point-order-types/pencil.cjs");
const {classify,decode,triples}=algebra(10);
function signature(w) {
  const lines=new Map();
  for(let i=0;i<120;i++)if(w[i]==="0") {
    const [a,b,c]=triples[i],m=(1<<a)|(1<<b)|(1<<c);
    for(const k of [10*a+b,10*a+c,10*b+c])lines.set(k,(lines.get(k)||0)|m);
  }
  const ff=[...new Set(lines.values())];
  return Array.from({length:10},(_,i)=>ff.filter(m=>(m>>i)&1).map(m=>m.toString(2).replace(/0/g,"").length).sort().join("")).sort().join("|");
}
const rows=(p)=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).map(JSON.parse);
const roots=rows(path.join(process.argv[3],'classes.jsonl'));
const profiles=new Set(roots.map(r=>signature(r.word)));
const by=new Map(roots.map(r=>[r.key,r]));
const historic=new Set(),real=new Set();
for(const line of fs.readFileSync(process.argv[2],"ascii").trim().split(/\r?\n/)){
 const [w,m]=line.split(" ");if(!profiles.has(signature(w)))continue;
 const k=classify(decode(w),false).key;
 if(!by.has(k))throw Error('Missing abstract record of same dense shape');
 if(by.get(k).marks!==+m)throw Error('Mark mismatch');historic.add(k);
}
const summary={count:0,marks:0,orbits:0};
const fd=fs.openSync(path.join(process.argv[3],'historic-keys.txt'),'w');
for (const k of [...historic].sort()){const r=by.get(k);summary.count++;summary.marks+=r.marks;summary.orbits+=r.orbits;fs.writeSync(fd,k+'\n');}
fs.closeSync(fd);
fs.writeFileSync(path.join(process.argv[3],'historic.json'),JSON.stringify(summary,null,2));console.log(summary);
