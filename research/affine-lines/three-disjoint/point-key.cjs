'use strict';
const {triples}=require('./word.cjs');
const labels=Array.from({length:10},(_,i)=>i);
function pointKey(chi,zero){
    const touched=new Set(zero.flat()),pivot=labels.find(i=>!touched.has(i));
    const at=(a,b,c)=>chi[100*a+10*b+c],tail=labels.filter(i=>i!==pivot),ref=tail[0],fl=[];
    for(const v of tail)fl[v]=v===ref?1:at(pivot,ref,v);
    const ring=tail.sort((a,b)=>-at(pivot,a,b)*fl[a]*fl[b]);
    let best=null,rep,roots;
    function root(i){while(roots[i]!==i)i=roots[i];return i;}
    for(let o=0;o<9;o++)for(const d of [1,-1]){
        const ord=[pivot,...tail.map((_,j)=>ring[(o+d*j+9)%9])],inv=[];
        for(let i=0;i<10;i++)inv[ord[i]]=i;
        const zi=zero.map(line=>{const [a,b,c]=line.map(i=>inv[i]).sort((a,b)=>a-b);return c*(c-1)*(c-2)/6+b*(b-1)/2+a;}).sort((a,b)=>a-b);
        let out=String.fromCharCode(...zi),relation=best===null?-1:out<best.slice(0,3)?-1:out>best.slice(0,3)?1:0;
        if(relation>0)continue;
        const [p,a,b]=ord,c=ord.slice(3).find(i=>at(a,b,i));
        const gp=at(a,b,c),ga=at(p,b,c),gb=at(p,a,c),gc=at(p,a,b),prod=gp*ga*gb*gc;
        const flip=[];flip[p]=gp*prod;flip[a]=ga*prod;flip[b]=gb*prod;flip[c]=gc*prod;
        for(const v of ord)if(!flip[v])flip[v]=at(p,a,v)*flip[p]*flip[a];
        let byte=0;
        for(let i=0;i<120;i++){
            const t=triples[i],u=ord[t[0]],v=ord[t[1]],z=ord[t[2]];
            byte=(byte<<1)|(at(u,v,z)*flip[u]*flip[v]*flip[z]>0?1:0);
            if((i&7)===7){
                if(!relation){const old=best.charCodeAt(out.length);if(byte>old){relation=1;break;}if(byte<old)relation=-1;}
                out+=String.fromCharCode(byte);byte=0;
            }
        }
        if(relation<0){best=out;rep=ord;roots=labels.slice();}
        else if(!relation)for(let i=0;i<10;i++)roots[root(ord[i])]=root(rep[i]);
    }
    return [best,new Set(labels.map(root)).size];
}
module.exports={pointKey};

