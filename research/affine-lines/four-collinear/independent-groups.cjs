'use strict';
const fs=require('fs'),path=require('path');
const {triples,decode}=require('./word.cjs');
const labels=[0,1,2,3,4,5,6,7,8,9];
function independent(chi){
    const at=(a,b,c)=>chi[100*a+10*b+c];let bestMask=1024,best=null,rep,roots,group=0;
    function root(i){while(roots[i]!==i)i=roots[i];return i;}
    for(let p=4;p<10;p++){
        const tail=labels.filter(j=>j!==p),cut=tail[0],fl=[];
        for(const v of tail)fl[v]=v===cut?1:at(p,cut,v);
        const ring=tail.sort((a,b)=>-at(p,a,b)*fl[a]*fl[b]);
        for(let shift=0;shift<9;shift++)for(const d of [1,-1]){
            const ord=[p];let mask=0;
            for(let j=0;j<9;j++){const v=ring[(shift+j*d+9)%9];ord.push(v);mask=mask*2+Number(v<4);}
            if(mask>bestMask)continue;
            const a=ord[1],b=ord[2],c=ord.slice(3).find(i=>at(a,b,i));
            const gp=at(a,b,c),ga=at(p,b,c),gb=at(p,a,c),gc=at(p,a,b),g=gp*ga*gb*gc;
            const flip=[];flip[p]=gp*g;flip[a]=ga*g;flip[b]=gb*g;flip[c]=gc*g;
            for(const v of tail)if(!flip[v])flip[v]=at(p,a,v)*flip[p]*flip[a];
            let out='',relation=best===null||mask<bestMask?-1:0,acc=0;
            for(let j=0;j<120;j++){
                const t=triples[j],x=ord[t[0]],y=ord[t[1]],z=ord[t[2]];
                acc=(acc<<1)|Number(at(x,y,z)*flip[x]*flip[y]*flip[z]>0);
                if((j&7)===7){
                    if(relation===0){const prev=best.charCodeAt(j>>3);if(acc>prev){relation=1;break;}if(acc<prev)relation=-1;}
                    out+=String.fromCharCode(acc);acc=0;
                }
            }
            if(relation<0){bestMask=mask;best=out;rep=ord;roots=labels.slice();group=1;}
            else if(relation===0){group++;for(let i=0;i<10;i++)roots[root(ord[i])]=root(rep[i]);}
        }
    }
    return [String.fromCharCode(bestMask)+best,new Set(labels.map(root)).size,group];
}
const data=fs.readFileSync(process.argv[2]),unique=new Set();let sum=0;
const {key:primary}=require('./key.cjs');
for(let i=0;i<data.length;i+=16){
    let s='';for(let j=0;j<120;j++)s+=j<4?'0':(data[i+(j>>3)]&(128>>(j&7)))?'+':'-';
    const ch=decode(s),[key,m,g]=independent(ch),other=primary(ch,[0,1,2,3]);if(other[2]!==g||unique.has(key)||m!==data[i+15])throw Error('Partition mismatch');
    unique.add(key);sum+=m;
}
console.log({classes:unique.size,marks:sum});
