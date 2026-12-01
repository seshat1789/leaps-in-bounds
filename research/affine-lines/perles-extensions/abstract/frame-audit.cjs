const fs=require('fs'),path=require('path'),w=__dirname,frame=require('./frame.cjs');
const rows=fs.readFileSync(path.join(w,'types.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
const parent=rows[0].word.slice(0,84),left=new Map(),right=new Map();
for(const line of fs.readFileSync(path.join(w,'extensions.tsv'),'utf8').trim().split('\n')){
 const [suffix,key]=line.split('\t'),m=frame.decode(parent+suffix),[b,marks]=frame.canonical(m,frame.frameData(m)),k=b.toString('hex');
 if(left.has(key)&&left.get(key)!==k||right.has(k)&&right.get(k)!==key||marks!==rows.find(r=>r.key===key).marks)throw Error('Partition mismatch');
 left.set(key,k);right.set(k,key);
}
if(left.size!==118||right.size!==118)throw Error('Expected partition size');
console.log('All 220 word partitions and markings match');
