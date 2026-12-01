'use strict';
// Compare the two triple-line charts of a nine-point deletion, transport the
// tenth point through every minimizing chart, and retain the least suffix.
const fs=require('fs'),path=require('path');
const [cache,jsonl,out]=process.argv.slice(2);
const triples=[];for(let c=2;c<10;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)triples.push([a,b,c]);
function decode(word) {
    const raw=new Int8Array(1000);
    for(let i=0;i<word.length;i++){
        const [a,b,c]=triples[i],s=word[i]==='+'?1:word[i]==='-'?-1:0;
        raw[100*a+10*b+c]=raw[100*b+10*c+a]=raw[100*c+10*a+b]=s;
        raw[100*b+10*a+c]=raw[100*a+10*c+b]=raw[100*c+10*b+a]=-s;
    }
    return raw;
}
function frames(raw,labels,lines) {
    const at=(a,b,c)=>raw[100*a+10*b+c];
    let best=null,frames=[];
    for(const line of lines){
        const finite=labels.filter(i=>!line.includes(i));
        for(const a of line){
            const [h,k]=line.filter(i=>i!==a),sign=[];
            for(const i of finite)sign[i]=at(a,h,i);
            const sorted=finite.slice().sort((i,j)=>-at(a,i,j)*sign[i]*sign[j]);
            for(const seq of [sorted,sorted.slice().reverse()])for(const [b,c] of [[h,k],[k,h]]){
                const order=[a,b,c,...seq],p=seq[0],q=seq[1],flip=[];
                const ga=at(b,p,q),gb=at(a,p,q),gp=at(a,b,q),gq=at(a,b,p),prod=ga*gb*gp*gq;
                flip[a]=ga*prod;flip[b]=gb*prod;flip[p]=gp*prod;flip[q]=gq*prod;
                flip[c]=at(a,p,c)*flip[a]*flip[p];
                for(const i of seq.slice(2))flip[i]=at(a,b,i)*flip[a]*flip[b];
                let key='',relation=best===null?-1:0;
                for(let j=0;j<84;j++){
                    const t=triples[j],x=order[t[0]],y=order[t[1]],z=order[t[2]];
                    const code=49+at(x,y,z)*flip[x]*flip[y]*flip[z];
                    if(relation===0){
                        relation=Math.sign(code-best.charCodeAt(j));
                        if(relation>0)break;
                    }
                    key+=String.fromCharCode(code);
                }
                if(relation<0){best=key;frames=[{order,flip}];}
                if(relation===0)frames.push({order,flip});
            }
        }
    }
    return {key:best,frames};
}
const map=new Map(),outputs={positive:new Map(),negative:new Map()};
for(const side of ['negative','positive']){
    const rows=fs.readFileSync(path.join(cache,side+'-parents.txt'),'ascii').trim().split(/\r?\n/);
    let count=0;
    rows.forEach((word,id)=>{
        const zeros=Array.from(word.matchAll(/0/g),m=>triples[m.index]);
        if(zeros.length!==2||zeros[0].some(a=>zeros[1].includes(a)))return;
        const fr=frames(decode(word),[0,1,2,3,4,5,6,7,8],zeros);
        if(map.has(fr.key))throw Error('Repeated nine-point catalog key');
        map.set(fr.key,{...fr,side,id});count++;
    });
    console.log(side,count);
}
const mask=(1n<<36n)-1n;
for(const text of fs.readFileSync(jsonl,'ascii').trim().split(/\r?\n/)){
    const row=JSON.parse(text),lines=row.zeros.map(i=>triples[i]),degrees=Array(10).fill(0);
    for(const line of lines)for(const i of line)degrees[i]++;
    const middle=lines.find(line=>line.filter(i=>degrees[i]===2).length===2);
    const x=middle.find(i=>degrees[i]===1),outer=lines.filter(line=>line!==middle);
    const raw=decode(row.word),old=Array.from({length:10},(_,i)=>i).filter(i=>i!==x);
    const src=frames(raw,old,outer),ref=map.get(src.key);
    if(!ref)throw Error('Unknown nine-point minor');
    let minZ=mask,minP=mask;
    const ff=src.frames[0];
    for(const target of ref.frames){
        const perm=[],sign=[];
        for(let i=0;i<9;i++){
            const a=target.order[i],b=ff.order[i];perm[a]=b;sign[a]=ff.flip[b]*target.flip[a];
        }
        let z=0n,p=0n,j=0n;
        for(let b=1;b<9;b++)for(let a=0;a<b;a++,j++){
            const v=raw[100*perm[a]+10*perm[b]+x]*sign[a]*sign[b];
            if(v===0)z|=1n<<j;else if(v>0)p|=1n<<j;
        }
        const neg=mask^z^p;if(neg<p)p=neg;
        if(z<minZ||z===minZ&&p<minP){minZ=z;minP=p;}
    }
    const key=Buffer.alloc(20);key.writeInt32LE(ref.id);key.writeBigUInt64LE(minZ,4);key.writeBigUInt64LE(minP,12);
    const table=outputs[ref.side],hex=key.toString('hex');
    if(table.has(hex))throw Error('Two different seed classes mapped to the same signed census key');
    table.set(hex,row.marks);
}
for(const side of ['negative','positive']){
    const table=outputs[side],list=[...table.entries()].sort();
    fs.writeFileSync(path.join(out,'forbidden-'+side+'.bin'),Buffer.concat(list.map(([k,m])=>Buffer.concat([Buffer.from(k,'hex'),Buffer.from([m])]))));
    console.log(side,list.length,list.reduce((s,x)=>s+x[1],0));
}
