'use strict';
const fs=require('node:fs'),path=require('node:path');
const [cache,label,core,expectedPath,degreeArg]=process.argv.slice(2);
const degree=Number(degreeArg||2);
const {enumerate,parseParent}=require(path.resolve(core));
const read=name=>fs.readFileSync(path.join(cache,label+'-'+name+'.txt'),'ascii').trimEnd().split(/\r?\n/);
const parents=read('parents'),actions=new Map(),expected=new Map();
for(const row of read('actions')){
    const [index,order,words]=row.split(' ');actions.set(+index,words.split(','));
}
for(const row of fs.readFileSync(expectedPath,'ascii').trim().split(/\r?\n/)){
    const [i,...rest]=row.split(' ').map(Number);expected.set(i,rest);
}
const pairs=[];
for(let j=1;j<9;j++)for(let i=0;i<j;i++)pairs.push([i,j]);
function action(word){
    const a=Array.from(word,c=>c.charCodeAt(0)-65),v=a.map(x=>x%9);
    const rel=[],moved=[];
    for(const [i,j] of pairs){
        const x=v[i],y=v[j],hi=Math.max(x,y),lo=Math.min(x,y);
        moved.push(hi*(hi-1)/2+lo);
        rel.push(((x>y) !== ((a[i]>=9)!==(a[j]>=9)))?-1:1);
    }
    return {rel,moved,fixed:1+v.filter((x,i)=>x===i).length};
}
function fixes(s,a){
    let orient=0;
    for(let i=0;i<36;i++){
        const x=s[i],y=s[a.moved[i]];
        if(x==='0'||y==='0'){if(x!==y)return false;continue;}
        const sign=(x===y?1:-1)*a.rel[i];
        if(orient&&orient!==sign)return false;
        orient=sign;
    }
    return true;
}
let rows=0,all=0,classes=0,marks=0;
for(let i=0;i<parents.length;i++){
    if(!expected.has(i))continue;
    const triples=[];for(let c=2;c<9;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)triples.push([a,b,c]);
    const zeros=Array.from(parents[i].matchAll(/0/g),m=>triples[m.index]);
    if(zeros.length!==2||zeros[0].some(x=>zeros[1].includes(x)))throw Error('wrong parent shape');
    const group=(actions.get(i)||['ABCDEFGHI']).map(action);
    parseParent(parents[i]);
    let raw=0,extra=0,markExtra=0;
    for(let j=0;j<36;j++){
        const [u,v]=pairs[j];
        if(!(zeros[0].includes(u)&&zeros[1].includes(v)||zeros[0].includes(v)&&zeros[1].includes(u)))continue;
        enumerate(pairs[j],s=>{
        if(s.indexOf('0')!==j)return;
        let at=j,count=1;
        while((at=s.indexOf('0',at+1))>=0)count++;
        if(count!==1)return;
        raw++;
        for(const a of group)if(a.fixed<10&&fixes(s,a)){extra++;markExtra+=a.fixed;}
    });}
    const child=(raw+extra)/group.length,marked=(10*raw+markExtra)/group.length;
    const values=expected.get(i);
    if(!values||values[0]!==raw||values[1]!==child||values[2]!==marked)
        throw Error('Per-parent independent census mismatch at '+i+' '+[raw,child,marked]+' '+values);
    rows++;all+=raw;classes+=child;marks+=marked;
}
if(rows!==expected.size)throw Error('Missing control rows');
console.log(JSON.stringify({parentRows:rows,rawSuffixes:all,classes,markings:marks}));
