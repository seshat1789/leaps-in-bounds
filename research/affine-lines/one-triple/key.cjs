'use strict';
const {triples}=require('./word.cjs');
const labels=Array.from({length:10},(_,i)=>i);
function canonical(chi,line){
    const at=(a,b,c)=>chi[100*a+10*b+c],fin=labels.filter(i=>!line.includes(i));
    let best=null,rep,parents;
    function root(i){while(parents[i]!==i)i=parents[i];return i;}
    for(const a of line){
        const [h,k]=line.filter(i=>i!==a);
        const signs=[];for(const f of fin)signs[f]=at(a,h,f);
        const seq=fin.slice().sort((i,j)=>-at(a,i,j)*signs[i]*signs[j]);
        for(const sorted of [seq,seq.slice().reverse()])for(const [b,c] of [[h,k],[k,h]]){
            const order=[a,b,c,...sorted], p=sorted[0],q=sorted[1];
            const ga=at(b,p,q), gb=at(a,p,q), gp=at(a,b,q),gq=at(a,b,p), product=ga*gb*gp*gq;
            const flip=[];
            flip[a]=ga*product;flip[b]=gb*product;flip[p]=gp*product;flip[q]=gq*product;
            flip[c]=at(a,p,c)*flip[a]*flip[p];
            for(const f of sorted.slice(2))flip[f]=at(a,b,f)*flip[a]*flip[b];
            let out='',relation=best===null?-1:0,acc=0;
            for(let j=0;j<120;j++){
                const t=triples[j],x=order[t[0]],y=order[t[1]],z=order[t[2]];
                acc=(acc<<1)|Number(at(x,y,z)*flip[x]*flip[y]*flip[z]>0);
                if((j&7)===7){
                    if(relation===0){
                        const old=best.charCodeAt(j>>3);
                        if(acc>old){relation=1;break;}
                        if(acc<old)relation=-1;
                    }
                    out+=String.fromCharCode(acc);acc=0;
                }
            }
            if(relation<0){best=out;rep=order;parents=labels.slice();}
            else if(relation===0)for(let j=0;j<10;j++)parents[root(order[j])]=root(rep[j]);
        }
    }
    return [best,new Set(labels.map(root)).size];
}
module.exports={canonical};

