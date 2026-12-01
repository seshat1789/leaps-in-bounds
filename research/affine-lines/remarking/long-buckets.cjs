const fs=require("node:fs"),readline=require("node:readline");
const {decode,frameData,canonical,triples}=require("./long-orbits.cjs");
async function run(){
 const [witness,forbid,out]=process.argv.slice(2);
 const bad=new Set(fs.readFileSync(forbid,"utf8").trim().split(/\r?\n/).map(x=>JSON.parse(x).key));
 const bins=new Map(), byFlat={};let records=0,removed=0;
 for await(const line of readline.createInterface({input:fs.createReadStream(witness),crlfDelay:Infinity})){
   const r=JSON.parse(line);
   if(bad.has(r.key)){removed++;continue;}
   const d=Array(10).fill(0);
   triples.forEach(([a,b,c],i)=>{if(r.word[i]==="0"){d[a]++;d[b]++;d[c]++;}});
   const sorted=d.slice().sort((a,b)=>a-b);
   let h=0n;for(const x of sorted)h=(h<<6n)|BigInt(x);
   let labels=[0,1,2,3,4,5,6,7,8,9];
   if(r.markings!==10){
     if(r.max===9)labels=[d.indexOf(0),d.indexOf(Math.max(...d))];
     else {
       const chi=decode(r.word),[key,num,representatives]=canonical(chi,frameData(chi));
       if(key.toString("base64")!==r.key||num!==r.markings)throw Error("projective canonical mismatch");
       labels=representatives;
     }
   }
   for(const v of labels){
     const key=h.toString(16)+" "+d[v];bins.set(key,1+(bins.get(key)||0));
   }
   byFlat[r.max]=(byFlat[r.max]||0)+labels.length;records++;
 }
 const expected=[3243724,36206,356,11,2];
 if(removed!==207||expected.some((v,i)=>byFlat[5+i]!==v))throw Error("largest-flat totals differ: "+JSON.stringify(byFlat));
 fs.writeFileSync(out,[...bins.entries()].sort().map(([k,n])=>k+" "+n+"\n").join(""));
 console.log(JSON.stringify({retainedProjectiveClasses:records,excludedForbidden:removed,largestFlats:byFlat,buckets:bins.size}));
}
run().catch(e=>{console.error(e);process.exit(1);});
