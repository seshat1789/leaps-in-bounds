'use strict';
const old=Array.from({length:9},(_,i)=>i);
const triples=[];
for(let c=2;c<9;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)triples.push([a,b,c]);
function tensor(word){
    const t=new Int8Array(729);
    for(let i=0;i<84;i++){
        const [a,b,c]=triples[i],s='-0+'.indexOf(word[i])-1;
        t[81*a+9*b+c]=t[81*b+9*c+a]=t[81*c+9*a+b]=s;
        t[81*b+9*a+c]=t[81*c+9*b+a]=t[81*a+9*c+b]=-s;
    }
    return t;
}
function canonical(word){
    const chi=tensor(word),at=(a,b,c)=>chi[81*a+9*b+c];
    let best=null,orders;
    for(const pivot of old){
        const tail=old.filter(v=>v!==pivot),ref=tail[0],fl=[];
        for(const v of tail)fl[v]=v===ref?1:at(pivot,ref,v);
        const ring=tail.sort((a,b)=>-at(pivot,a,b)*fl[a]*fl[b]);
        for(let shift=0;shift<8;shift++)for(const d of [1,-1]){
            const p=[pivot,...old.slice(0,8).map(i=>ring[(shift+i*d+8)&7])];
            const [a,b,c,e]=p;
            const sa=at(b,c,e),sb=at(a,c,e),sc=at(a,b,e),se=at(a,b,c),prod=sa*sb*sc*se;
            const g=[];g[a]=sa*prod;g[b]=sb*prod;g[c]=sc*prod;g[e]=se*prod;
            for(let i=4;i<9;i++)g[p[i]]=at(a,b,p[i])*g[a]*g[b];
            let out='',relation=best===null?-1:0,acc=0;
            for(let j=0;j<84;j++){
                const v=triples[j],x=p[v[0]],y=p[v[1]],z=p[v[2]];
                acc=(acc<<1)|Number(at(x,y,z)*g[x]*g[y]*g[z]>0);
                if((j&7)===7||j===83){
                    if(relation===0){
                        const prev=best.charCodeAt(j>>3);
                        if(acc>prev){relation=1;break;}
                        if(acc<prev)relation=-1;
                    }
                    out+=String.fromCharCode(acc);acc=0;
                }
            }
            if(relation<0){best=out;orders=[];}
            if(relation<=0)orders.push({p,g});
        }
    }
    return {key:best,orders};
}
module.exports={canonical,tensor,triples};
