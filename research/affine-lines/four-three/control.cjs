const fs=require('fs'),path=require('path'),base=__dirname,cache=process.argv[2];
const {parseParent,enumerate}=require(path.join(base,'extensions.cjs'));
const {triples}=require(path.join(base,'word.cjs'));
for(const set of ['positive','negative']){
 let parents=0,probed=0,raw=[0,0],start=Date.now();
 const out=[];for(const [id,w] of fs.readFileSync(path.join(cache,set+'-parents.txt'),'utf8').trim().split(/\r?\n/).entries()){
 const z=triples.slice(0,84).filter((t,i)=>w[i]==='0');
 if(z.length!==4)continue;const line=new Set(z.flat());if(line.size!==4)continue;parents++;
 const before=[...raw];probed++;parseParent(w);
 for(let b=1;b<9;b++)for(let a=0;a<b;a++){const i=Number(line.has(a))+Number(line.has(b));if(i<2)enumerate([a,b],s=>{if(s.split('0').length===2)raw[i]++;});}
 out.push(id+' '+(raw[0]-before[0])+' '+(raw[1]-before[1]));
 }fs.writeFileSync(path.join(cache,set+'-js.txt'),out.join('\n')+'\n');console.log({set,parents,probed,raw,seconds:(Date.now()-start)/1000});
}
