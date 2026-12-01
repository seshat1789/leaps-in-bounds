const fs=require('fs'),path=require('path'),{canon,word:unpack}=require('./key.cjs');
const {enumerate,parseParent}=require('./extensions.cjs');
const {decode,triples}=require('./canonical.cjs');
const d=process.env.TRIANGLE_CACHE||__dirname,rows=fs.readFileSync(path.join(d,'parents.txt'),'utf8').trim().split(/\r?\n/);
const limit=+(process.argv[2]||rows.length),step=64;
const out=path.join(d,process.argv[3]||'chunks');fs.mkdirSync(out,{recursive:true});
for(let i=0;i<limit;i+=step){
 const name=path.join(out,i.toString().padStart(5,'0'));if(fs.existsSync(name+'.json'))continue;
 const keys=new Map();let raw=0;const end=Math.min(i+step,limit);
 for(const w of rows.slice(i,end)){
  const lines=triples.slice(0,84).filter((t,j)=>w[j]==='0'),v=lines[0].find(x=>lines[1].includes(x));
  parseParent(w);
  for(const a of lines[0].filter(x=>x!==v))for(const b of lines[1].filter(x=>x!==v)){
   enumerate([a,b],ext=>{
    if(ext.indexOf('0')!==ext.lastIndexOf('0'))return;
    raw++;const [k,m,g]=canon(decode(w+ext),[...lines,[a,b,9]]);
    if(keys.has(k)&&keys.get(k)!==16*m+g)throw Error('orbit mismatch');
    keys.set(k,16*m+g);
   })
  }
 }
 const buf=Buffer.alloc(keys.size*25);let j=0;
 for(const [k,v] of keys){buf.write(k,j,24,'latin1');buf[j+24]=v;j+=25}
 fs.writeFileSync(name+'.bin',buf);fs.writeFileSync(name+'.json',JSON.stringify({i,end,raw,unique:keys.size}));
 if(i%2048===0)console.log(i,end,raw,keys.size);
}
