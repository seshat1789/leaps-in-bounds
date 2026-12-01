'use strict';
const fs=require('fs'),path=require('path');
const frame=require(path.resolve(process.argv[3]));
const dir=path.resolve(process.argv[2]),classes=new Map(),templates=new Map();
for(const name of ['fixed-neg.txt','fixed-pos.txt']){
    const list=fs.readFileSync(path.join(dir,name),'ascii').trim().split(/\r?\n/);
    for(let i=0;i<list.length;i++){
        const w=list[i],raw=frame.decode(w),zeros=w.replace(/[+-]/g,'1');
        let info=templates.get(zeros);
        if(!info){
            if(templates.size>16000)templates.clear();
            info=frame.frameData(raw);templates.set(zeros,info);
        }
        const [key,mark]=frame.canonical(raw,info),hex=key.toString('hex');
        if(mark===10||classes.has(hex)&&classes.get(hex)!==mark)throw Error('Fixed-label automorphism mark mismatch');
        classes.set(hex,mark);
    }
}
const all=[...classes.keys()].sort(),buf=Buffer.concat(all.map(s=>Buffer.from(s,'hex')));
const digest=require('crypto').createHash('sha256').update(buf).digest('hex');
if(all.length!==50812||digest!=='032f3a0d1d5baf27055e765c242cb885135a0a1e18074a5daf107ead07afbf91')throw Error('Fixed-label catalogue differs from reference');
fs.writeFileSync(path.join(dir,'fixed-label-keys.bin'),buf);
fs.writeFileSync(path.join(dir,'fixed-label-marks.bin'),Buffer.from(all.map(k=>classes.get(k))));
console.log({classes:all.length,sha256:digest});
