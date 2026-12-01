'use strict';
const triples=[];
for(let c=2;c<10;c++)for(let b=1;b<c;b++)for(let a=0;a<b;a++)triples.push([a,b,c]);
function decode(word){
    const chi=new Int8Array(1000);
    for(let i=0;i<120;i++){
        const [a,b,c]=triples[i],s='-0+'.indexOf(word[i])-1;
        if(s< -1)throw Error('Invalid sign');
        chi[100*a+10*b+c]=chi[100*b+10*c+a]=chi[100*c+10*a+b]=s;
        chi[100*b+10*a+c]=chi[100*c+10*b+a]=chi[100*a+10*c+b]=-s;
    }
    return chi;
}
module.exports={triples,decode};
