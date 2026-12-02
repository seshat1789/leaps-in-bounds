const fs=require('fs');
const sibling=(rel)=>require(require('path').join(require('path').resolve(process.env.CENSUS_SIBLINGS||require('path').join(__dirname,'..')),rel));
const {classify,decode,triples}=sibling('ten-point-order-types/pencil.cjs').algebra(10);
const readline=require('readline');
async function collect(){
 const keys=new Map();
 for await(const l of readline.createInterface({input:fs.createReadStream(process.argv[2]),crlfDelay:Infinity})){
    const [word,m]=l.split(' ');
    const byPair=new Map();
    for(let i=0;i<120;i++)if(word[i]==='0'){
      const [a,b,c]=triples[i],mask=1<<a|1<<b|1<<c;
      for(const p of [10*a+b,10*a+c,10*b+c])byPair.set(p,(byPair.get(p)||0)|mask);
    }
    let weight=0;
    for(const flat of new Set(byPair.values()))weight+=flat.toString(2).replace(/0/g,'').length-2;
    if(weight!==8)continue;
    const k=classify(decode(word),false).key;
    if(keys.has(k))throw Error('repeated historical class');
    keys.set(k,Number(m));
 }
 fs.writeFileSync(process.argv[3],[...keys.keys()].sort().map(k=>k+' '+keys.get(k)+'\n').join(''));
 console.log(keys.size);
}
collect().catch(e=>{console.error(e);process.exitCode=1;});
