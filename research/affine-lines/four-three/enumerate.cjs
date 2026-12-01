const fs=require('fs'),path=require('path'),base=__dirname, cache=process.argv[2];
const {parseParent,enumerate}=require(path.join(base,'extensions.cjs'));
const {triples}=require(path.join(base,'word.cjs'));
const {key}=require('./key.cjs'),{decode}=require(path.join(base,'word.cjs'));
const maps=[new Map(),new Map()];
for(const set of ['positive','negative']){
 let parents=0,probed=0,raw=[0,0],start=Date.now();
 for(const w of fs.readFileSync(path.join(cache,set+'-parents.txt'),'utf8').trim().split(/\r?\n/)){
 const z=triples.slice(0,84).filter((t,i)=>w[i]==='0');
 if(z.length!==4)continue;const line=new Set(z.flat());if(line.size!==4)continue;parents++;
 probed++;parseParent(w);
 for(let b=1;b<9;b++)for(let a=0;a<b;a++){const i=Number(line.has(a))+Number(line.has(b));if(i<2)enumerate([a,b],s=>{if(s.split('0').length!==2)return;raw[i]++;const [k,m,g]=key(decode(w+s),[...line],[a,b,9]); const v=m+256*g,prev=maps[i].get(k);if(prev&&prev!==v)throw Error('marks');maps[i].set(k,v);});}
 }console.log({set,parents,probed,raw,seconds:(Date.now()-start)/1000});
}

for(const [i,map] of maps.entries()){
 const keys=[...map.keys()].sort(),buf=Buffer.alloc(18*keys.length);let marks=0;
 for(const [j,k] of keys.entries()){buf.write(k,j*18,16,'latin1');buf.writeUInt16LE(map.get(k),j*18+16);marks+=map.get(k)%256;}
 const name=['disjoint','intersecting'][i];fs.writeFileSync(path.join(cache,name+'.bin'),buf);console.log({name,classes:keys.length,marks});
}
