const fs=require("fs"),path=require("path");
const {setBracket,projectiveClass,colex,labels}=require("./oriented-canonical.cjs");
const input=JSON.parse(fs.readFileSync(process.argv[2]));
const T=colex(labels,3),groups=new Map(),types=new Map(),parentBins=new Map();
for(const [id,sig,H,c,g] of input){
  const m=new Int8Array(1000);
  T.forEach(([a,b,c],i)=>setBracket(m,a,b,c,"-0+".indexOf(sig[i])-1));
  const {key,markingOrbits}=projectiveClass(m);
  if(types.has(key)&&types.get(key).H!==H)throw Error("invariance");
  types.set(key,{H,q:markingOrbits});
  const k=[id,H,c,g].join(" ");
  parentBins.set(k,(parentBins.get(k)||0)+1);
}
for(const [key,v] of parentBins){
  const [id,H,c,g]=key.split(" ");
  if(!groups.has(H))groups.set(H,{weight:{},ordinary:{}});
  const b=groups.get(H);b.weight[c]=(b.weight[c]||0)+v*144/Number(g);b.ordinary[c]=(b.ordinary[c]||0)+Math.ceil(v/Number(g));
}
const exact=new Map();
for(const {H,q} of types.values())exact.set(H,(exact.get(H)||0)+q);
let bound=0,actual=0;
for(const [H,b] of groups){
  let h=BigInt("0x"+H),n={};
  for(let i=0;i<10;i++){let c=Number(h&63n);n[c]=(n[c]||0)+1;h>>=6n;}
  let best=0n,den=1n;
  for(const [c,x] of Object.entries(b.weight)){
    let a=BigInt(x),d=BigInt(144*n[c]);
    if(a*den>best*d){best=a;den=d;}
  }
  let lower=0;
  for(const [c,m] of Object.entries(n))lower+=Math.max(b.ordinary[c]||0,Number((best*BigInt(m)+den-1n)/den));
  if(lower>exact.get(H))throw Error("lower exceeds full re-marking");
  bound+=lower;actual+=exact.get(H);
}
console.log(JSON.stringify({markedSignatures:input.length,projectiveClasses:types.size,incidenceBuckets:groups.size,certifiedMarkings:bound,exactMarkingOrbits:actual}));
