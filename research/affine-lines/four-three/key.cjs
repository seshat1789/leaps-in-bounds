'use strict';
const {triples}=require('./word.cjs');
const labels=[0,1,2,3,4,5,6,7,8,9];
function key(chi,line,short){
    const at=(a,b,c)=>chi[100*a+10*b+c],fin=labels.filter(i=>!line.includes(i));
    const q=fin[0],ref=line[0],fl=[];
    for(const v of line)fl[v]=v===ref?1:at(q,ref,v);
    const ring=line.slice().sort((a,b)=>-at(q,a,b)*fl[a]*fl[b]);
    let best=null,rep,roots,group=0;
    function root(i){while(roots[i]!==i)i=roots[i];return i;}
    for(let o=0;o<4;o++)for(const d of [1,-1]){
        const ln=ring.map((_,j)=>ring[(o+d*j+4)%4]),[a,b,c,e]=ln,sg=[];
        if(short.includes(a)||short.includes(b))continue;
        for(const v of fin)sg[v]=at(a,b,v);
        const seq=fin.slice().sort((x,y)=>-at(a,x,y)*sg[x]*sg[y]);
        for(const fs of [seq,seq.slice().reverse()]){
            const [p,q]=fs,ord=[...ln,...fs],ga=at(b,p,q),gb=at(a,p,q),gp=at(a,b,q),gq=at(a,b,p),prod=ga*gb*gp*gq;
            const flip=[];flip[a]=ga*prod;flip[b]=gb*prod;flip[p]=gp*prod;flip[q]=gq*prod;
            flip[c]=at(a,p,c)*flip[a]*flip[p];flip[e]=at(a,p,e)*flip[a]*flip[p];
            for(const f of fs.slice(2))flip[f]=at(a,b,f)*flip[a]*flip[b];
            const zi=triples.findIndex(t=>t.every(j=>short.includes(ord[j])));
            let out=String.fromCharCode(zi),relation=best===null?-1:Math.sign(zi-best.charCodeAt(0)),acc=0;
            for(let i=0;i<120;i++){
                const t=triples[i],x=ord[t[0]],y=ord[t[1]],z=ord[t[2]];
                acc=(acc<<1)|Number(at(x,y,z)*flip[x]*flip[y]*flip[z]>0);
                if((i&7)===7){
                    if(relation===0){const prev=best.charCodeAt(1+(i>>3));if(acc>prev){relation=1;break;}if(acc<prev)relation=-1;}
                    out+=String.fromCharCode(acc);acc=0;
                }
            }
            if(relation<0){best=out;rep=ord;roots=labels.slice();group=1;}
            else if(relation===0){group++;for(let j=0;j<10;j++)roots[root(ord[j])]=root(rep[j]);}
        }
    }
    return [best,new Set(labels.map(root)).size,group];
}
module.exports={key};
