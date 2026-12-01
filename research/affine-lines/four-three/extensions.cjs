'use strict';
// An independent count using the cyclic order of all old rays at each pivot.
// Each rank-two ray/sector restricts the available states at earlier pivots.
const n=9;
const labels = Array.from({length:n}, (_,i)=>i);
const all = (1<<n)-1;
const chi = new Int8Array(n**3);
function sign(p,q,i) { return chi[(p*n+q)*n+i]; }
function parseParent(line) {
    let k=0;
    for(let c=2;c<n;c++) for(let b=1;b<c;b++) for(let a=0;a<b;a++) {
        const s={'-':-1,'0':0,'+':1}[line[k++]];
        chi[(a*n+b)*n+c]=chi[(b*n+c)*n+a]=chi[(c*n+a)*n+b]=s;
        chi[(b*n+a)*n+c]=chi[(a*n+c)*n+b]=chi[(c*n+b)*n+a]=-s;
    }
    if(k!==line.length) throw Error('Chirotope length mismatch');
}
function contraction(p) {
    // Choose the same orientation in a half circle starting at reference.
    // The undirected ray groups are cyclically ordered. After the new vector
    // crosses one group, all its signed entries reverse at the same time.
    const ref=labels.find(i=>i!==p);
    const basis=labels.find(i=>sign(p,ref,i)!==0);
    const orient=labels.map(i=>sign(p,ref,i) || sign(p,i,basis)*sign(p,ref,basis));
    const sorted=labels.filter(i=>i!==p).sort((a,b)=>-sign(p,a,b)*orient[a]*orient[b]);
    const groups=[];
    for(const i of sorted) {
        if(!groups.length || sign(p,groups[groups.length-1][0],i)) groups.push([]);
        groups[groups.length-1].push(i);
    }
    const dirs=[];
    for(let j=0;j<groups.length;j++) {
        const representative=groups[j][0];
        const next=groups[(j+1)%groups.length][0];
        // A ray in this half circle and the open sector after it.
        const a=labels.map(i=>orient[representative]*sign(p,i,representative));
        const b=labels.map(i=>a[i] || (j+1===groups.length?-1:1)*orient[next]*sign(p,i,next));
        dirs.push(a,b,a.map(v=>-v),b.map(v=>-v));
    }
    return dirs;
}
function pop(bits) {
    bits -= (bits>>>1)&0x55555555;
    bits = (bits&0x33333333) + ((bits>>>2)&0x33333333);
    return (((bits+(bits>>>4))&0x0f0f0f0f)*0x01010101)>>>24;
}
function enumerate(flat,emit) {
    
    const chosen=new Array(n);
    const rows=labels.map(contraction);
    const masks=rows.map(states=>{
        const bySign=labels.map(()=>[0,0,0]);
        states.forEach((state,k)=>state.forEach((s,j)=>bySign[j][s+1]|=1<<k));
        return bySign;
    });
    const allowed=rows.map((states,p)=>states.map(row=>labels.map(q=>masks[q][p][1-row[q]])));
    const domains=Array.from({length:n+1},()=>new Int32Array(n));
    rows.forEach((states,p)=>domains[0][p]=states.length===32?-1:(1<<states.length)-1);
    const pivot=flat[0], mate=flat[1];
    let mask=0;
    rows[pivot].forEach((row,k)=>{if(row[mate]===0)mask|=1<<k;});
    domains[0][pivot]&=mask;
    const orientationPivot=rows.reduce((best,s,p)=>s.length<rows[best].length?p:best,0);
    // Each positive ray/sector precedes its antipode by two entries in a block.
    domains[0][orientationPivot] &= 0x33333333;
    function visit(level,left) {
        const state=domains[level];
        let best=33, selected=-1;
        for(let mask=left;mask;mask&=mask-1) {
            const p=31-Math.clz32(mask&-mask),size=pop(state[p]);
            if(size<best) { best=size;selected=p; }
        }
        const remaining=left^(1<<selected);
        const choices=state[selected];
        if(!remaining) {
            for(let bits=choices;bits;bits&=bits-1){
                const flag=bits&-bits,k=31-Math.clz32(flag);
                chosen[selected]=rows[selected][k];
                let suffix="";
                for(let b=1;b<n;b++)for(let a=0;a<b;a++)suffix+="0+-".at(chosen[a][b]);
                emit(suffix);
            }
            return;
        }
        for(let bits=choices;bits;bits&=bits-1) {
            const flag=bits&-bits,k=31-Math.clz32(flag),restriction=allowed[selected][k];
            const next=domains[level+1];
            let todo=remaining;
            for(;todo;todo&=todo-1) {
                const j=31-Math.clz32(todo&-todo);
                next[j]=state[j]&restriction[j];
                if(!next[j]) break;
            }
            if(!todo) {
                chosen[selected]=rows[selected][k];
                visit(level+1,remaining);
            }
        }
    }
    visit(0,all);
}
module.exports={enumerate,parseParent,sign};
