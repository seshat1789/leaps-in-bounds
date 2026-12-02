const fs=require('fs'),A=require(require('path').join(process.env.CENSUS_SIBLINGS,'ten-point-order-types/pencil.cjs')).algebra(10),hist=new Set();
for(const l of fs.readFileSync(process.argv[2],'ascii').trim().split(/\r?\n/)){
 const [w,m]=l.split(' ');if(w.split('0').length<9)continue;
 const lines=new Map();
 A.triples.forEach(([a,b,c],i)=>{if(w[i]!=='0')return; const mask=1<<a|1<<b|1<<c;for(const p of [a*10+b,a*10+c,b*10+c])lines.set(p,(lines.get(p)||0)|mask);});
 const sets=[...new Set(lines.values())];const four=sets.filter(s=>s.toString(2).replace(/0/g,'').length===4);
 if(process.argv[4]==='disjoint'){if(sets.some(s=>s.toString(2).replace(/0/g,'').length>4)||!four.some((a,i)=>four.slice(i+1).some(b=>(a&b)===0)))continue;}else if(four.length!==3||four.reduce((a,b)=>a|b,0)!==1023)continue;
 const {key}=A.classify(A.decode(w),false);hist.add(key);
}
fs.writeFileSync(process.argv[3],[...hist].sort().join('\n')+'\n');console.log(hist.size);
