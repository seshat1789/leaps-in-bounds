'use strict';
const fs=require('node:fs'),path=require('node:path');
const [out,...files]=process.argv.slice(2);
const {decode,classify,chambers}=require('./pencil.cjs').algebra(10);
const keys=new Map(),exactWords=new Set(),sizes=[];
for(const name of files){
    const rows=fs.readFileSync(name,'ascii').trimEnd().split(/\r?\n/);let added=0;
    for(const text of rows){
        if(!text)continue;
        const word=name.endsWith('.jsonl')?JSON.parse(text).word:text;
        if(!word||word.length!==120)throw Error('Missing 120 signed brackets');
        if(exactWords.has(word))continue;exactWords.add(word);
        const mat=decode(word),{key,g}=classify(mat);
        if(g===1)throw Error('Asymmetric input to symmetric catalogue');
        if(keys.has(key)){if(keys.get(key).g!==g)throw Error('Group order changed');continue;}
        const {group}=classify(mat,true);
        if(group.length!==g||new Set(group.map(x=>x.perm.join(','))).size!==g)throw Error('Signed group inconsistency');
        const result=chambers(mat,group);
        keys.set(key,{key,g,...result,word});added++;
    }
    sizes.push([path.basename(name),rows.length,added]);console.log(sizes[sizes.length-1].join(' '));
}
const result=[...keys.values()].sort((a,b)=>a.key<b.key?-1:1);
fs.writeFileSync(out,result.map(r=>JSON.stringify(r)+'\n').join(''));
console.log({classes:keys.size,distinctWords:exactWords.size});
