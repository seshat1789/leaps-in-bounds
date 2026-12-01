'use strict';
const fs=require('fs'),path=require('path'),dir=process.argv[2];
const {triples,decode}=require('./word.cjs'),{key}=require('./key.cjs');
const labels=[0,1,2,3,4,5,6,7,8,9],lines=[];
for(let d=3;d<10;d++)for(let c=2;c<d;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)lines.push([a,b,c,d]);
const seeds=fs.readFileSync(path.join(dir,'seeds.txt'),'ascii').trim().split(/\r?\n/);
const rules=JSON.parse(fs.readFileSync(path.join(dir,'strict.json'),'ascii'));
const selected=[new Map(),new Map()];let tested=0,surviving=0;
for(const [id,word] of seeds.entries()){
    const chi=decode(word),at=(p,a,b)=>chi[100*p+10*a+b],rule=rules[id];
    for(const line of lines){
        const others=labels.filter(q=>!line.includes(q));let valid=true;
        for(const p of line){
            const inside=line.filter(z=>z!==p);
            for(let j=1;j<3&&valid;j++)for(let i=0;i<j;i++)for(let k=1;k<6&&valid;k++)for(let l=0;l<k;l++){
                const a=inside[i],b=inside[j],c=others[l],d=others[k];
                if(at(p,a,c)*at(p,b,d)!==at(p,a,d)*at(p,b,c)){valid=false;break;}
            }
        }
        if(!valid)continue;tested++;
        const zs=triples.flatMap((t,j)=>t.every(p=>line.includes(p))?[j]:[]),ss=word.split('');
        for(const j of zs)ss[j]='0';

        for(let ti=0;ti<120;ti++){
            const st=triples[ti],n=st.filter(p=>line.includes(p)).length;if(n>1)continue;
            const both=[...zs,ti];if(both.some(z=>rule.required.includes(z))||!rule.strict.some(t=>both.every(z=>!t.includes(z))))continue;
            let good=true;
            for(const p of st){
                const [a,b]=st.filter(v=>v!==p),out=labels.filter(v=>!st.includes(v));
                for(let j=1;j<out.length&&good;j++)for(let h=0;h<j;h++){
                    const c=out[h],d=out[j];if(at(p,a,c)*at(p,b,d)!==at(p,a,d)*at(p,b,c)){good=false;break;}
                }
            }
            if(!good)continue;ss[ti]='0';const [k,m,g]=key(decode(ss.join('')),line,st);ss[ti]=word[ti];selected[n].set(k,m+256*g);
        }
    }
}
for(const [i,map] of selected.entries()){
    const data=Buffer.alloc(map.size*18);let marks=0,j=0;
    for(const k of [...map.keys()].sort()){data.write(k,j,16,'latin1');data.writeUInt16LE(map.get(k),j+16);marks+=map.get(k)%256;j+=18;}
    const name=['disjoint','intersecting'][i];fs.writeFileSync(path.join(dir,name+'-seed.bin'),data);console.log({name,classes:map.size,marks});
}
