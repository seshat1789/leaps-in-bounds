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
const roots=fs.readFileSync(path.join(__dirname,"impossible.jsonl"),"ascii").trim().split(/\r?\n/).map(JSON.parse);
const profiles=new Set(roots.map(r=>signature(r.word)));
const keys=new Map(roots.map(r=>[classify(decode(r.word),false).key,r]));const before=keys.size;
for(const line of fs.readFileSync(process.argv[2],"ascii").trim().split(/\r?\n/)){
  const [w,m]=line.split(" ");
  if(!profiles.has(signature(w)))continue;
  const k=classify(decode(w),false).key;if(keys.has(k)){if(keys.get(k).markingOrbits!==+m)throw Error();keys.delete(k);}
}
const rows=[...keys.values()].map(({word,markingOrbits})=>({word,markingOrbits}));
fs.writeFileSync(path.join(__dirname,"outside-historic.json"),JSON.stringify(rows,null,2));
console.log({classes:before,new:rows.length,marks:rows.reduce((s,r)=>s+r.markingOrbits,0)});
