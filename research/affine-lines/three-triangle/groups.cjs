const fs=require('fs'),path=require('path'),Module=require('module'),{word}=require('./key.cjs');
const file=path.resolve(__dirname,'./canonical.cjs');
const source=fs.readFileSync(file,'utf8').replace('let best=null','let g=0,best=null').replace('best=buf.slice();','g=1;best=buf.slice();').replace('}else if(relation===0){','}else if(relation===0){g++;').replace('new Set(vertices.map(root)).size]','new Set(vertices.map(root)).size,g]');
const mod=new Module(file);mod._compile(source,file);
const {decode,frameData,canonical}=mod.exports;
const buf=fs.readFileSync(path.join(process.argv[2],'full-set/abstract.bin'));let tested=0,sym=0;
for(let j=0;j<buf.length;j+=25){
 const flags=buf[j+24],g=flags%16;
 if(g===1 && (j/25)%1021!==0)continue;
 const ch=decode(word(buf.toString('latin1',j,j+24))),[,m,h]=canonical(ch,frameData(ch));
 if(m*16+h!==flags)throw Error('wrong stabilizer '+j);
 tested++;if(g>1)sym++;
}
let info={tested,symmetric:sym,trivialSample:tested-sym};fs.writeFileSync(path.join(process.argv[2],'group-control.json'),JSON.stringify(info));console.log(info);

