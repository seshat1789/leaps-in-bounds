// Verify the projective representatives and count the affine markings, using
// dual-hyperplane chirotopes in Finschi reverse-lex combination order.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const elements = Array.from({length: 8}, (_, i) => i);

function popcount(x) {
    let count = 0;
    for (; x; x &= x-1) count++;
    return count;
}
const masks = Array.from({length: 256}, (_, i) => i).filter(x => popcount(x) === 4);
const bases = masks.map(m => elements.filter(i => m & (1 << i)));
function permutations(list, visit, at=0) {
    if (at === list.length) { visit(list); return; }
    for (let j=at; j<list.length; j++) {
        [list[at],list[j]]=[list[j],list[at]];
        permutations(list,visit,at+1);
        [list[at],list[j]]=[list[j],list[at]];
    }
}
function permutationSign(order) {
    let sign=1;
    for (let i=0;i<order.length;i++)
        for (let j=i+1;j<order.length;j++) if (order[i]>order[j]) sign=-sign;
    return sign;
}
function index(a,b,c,d) { return (a<<9)|(b<<6)|(c<<3)|d; }
const basisNumber = new Int16Array(4096);
bases.forEach((tuple,k) => permutations(tuple.slice(), order => {
    basisNumber[index(...order)] = (k+1)*permutationSign(order);
}));

// For each complementary basis pair F,G, the signed product
// sign(F,G)*chi(F)*chi(G) changes by one common sign under any relabeling
// and reorientation. In rank four the order of the two bases is immaterial.
const complements = [];
bases.forEach((b,k) => {
    const other = masks.indexOf(masks[k]^255);
    if (k<other) complements.push([k,other,permutationSign(b.concat(bases[other]))]);
});

function refinement(signs) {
    const zeros = masks.filter((_,k) => signs[k]===0);
    const pairs = elements.map(i => elements.map(j => {
        let absent=0, sum=0;
        const flags=(1<<i)|(1<<j);
        for (const [k,h,sign] of complements) {
            const intersection=masks[k]&flags;
            if (intersection && intersection!==flags) continue;
            const product=sign*signs[k]*signs[h];
            if (!product) absent++;
            sum+=product;
        }
        return [absent,sum,zeros.filter(m=>(m&flags)===flags).length];
    }));
    return [1,-1].map(factor=>{
        let colors=Array(8).fill(0);
        for (let r=0;r<3;r++) {
            const keys=elements.map(i=>{
                const neighbours=elements.filter(j=>i!==j).map(j=>{
                    const [absent,sum,zeros]=pairs[i][j];
                    return [absent,factor*sum,zeros,colors[j]].join(',');
                }).sort();
                return [colors[i],...neighbours].join(';');
            });
            const distinct=[...new Set(keys)].sort();
            colors=keys.map(k=>distinct.indexOf(k));
        }
        return colors;
    });
}

function normalizedSigns(signs,order) {
    // At each nonzero basis, greedily choose positive if the previous signs
    // leave that choice free. Binary elimination implements this without
    // enumerating all 2^9 reorientations and global sign choices.
    const pivots=new Int16Array(9);
    let result='';
    for (let k=0;k<70;k++) {
        const [a,b,c,d]=bases[k];
        const entry=basisNumber[index(order[a],order[b],order[c],order[d])];
        const sign=signs[Math.abs(entry)-1];
        if (!sign) { result+='0'; continue; }
        let rhs=Number((sign<0)!==(entry<0));
        let row=256|masks[k];
        while (row) {
            const bit=31-Math.clz32(row);
            if (!pivots[bit]) {
                pivots[bit]=(row<<1)|rhs;
                rhs=0;
                break;
            }
            row^=pivots[bit]>>1;
            rhs^=pivots[bit]&1;
        }
        result+=rhs?'-':'+';
    }
    return result;
}

function canonicalize(signs) {
    let best=null, reference=null, parent=null;
    function find(i) {
        while (parent[i]!==i) i=parent[i];
        return i;
    }
    function visit(order) {
        const key=normalizedSigns(signs,order);
        if (best===null || key<best) {
            best=key;
            reference=order.slice();
            parent=elements.slice();
        } else if (key===best) {
            // Two minimal labelings differ by a signed automorphism.
            for (const i of elements) parent[find(reference[i])]=find(order[i]);
        }
    }
    const processed=new Set();
    for (const colors of refinement(signs)) {
        if (processed.has(colors.join(','))) continue;
        processed.add(colors.join(','));
        const sorted=colors.slice().sort((a,b)=>a-b);
        const order=[];
        function recurse(used) {
            if (order.length===8) return visit(order);
            for (const i of elements) {
                if ((used&(1<<i)) || colors[i]!==sorted[order.length]) continue;
                order.push(i);
                recurse(used|(1<<i));
                order.pop();
            }
        }
        recurse(0);
    }
    return [best,[...new Set(elements.map(find))]];
}

// The golden-ratio matroid in Baker, Lorscheid and Zhang, Appendix A.3.5.
const nonbases='1234 1256 1357 1368 1478 2358 2457 2678 3456'.split(' ')
    .map(word=>[...word].map(x=>Number(x)-1));
const goldenSupports=new Set();
permutations(elements.slice(),p=>{
    const sets=nonbases.map(group=>group.reduce((m,i)=>m|(1<<p[i]),0));
    goldenSupports.add(sets.sort((a,b)=>a-b).join(','));
});

// A subset has rank equal to its largest independent sub-subset. An independent
// subset is precisely one contained in a nonvanishing maximal minor.
const parityOfSize=Array.from({length:256},(_,s)=>popcount(s)%2?-1:1);
const betaCache=new Map();
const tripleExtensions=Array.from({length:256},(_,s)=>s).filter(s=>popcount(s)===3).map(s=>[
    s,elements.filter(i=>!(s&(1<<i))).map(i=>[i,masks.indexOf(s|(1<<i))])
]);
function vertexCounts(signs,marks) {
    const flats=new Set();
    for (const [s,extensions] of tripleExtensions) {
        let flat=s, independent=false;
        for (const [i,k] of extensions) {
            if (signs[k]) independent=true;
            else flat|=1<<i;
        }
        if (independent) flats.add(flat);
    }
    return marks.map(j=>[...flats].filter(flat=>!(flat&(1<<j))).length);
}
function boundedChambers(signs) {
    const support=signs.map(v=>v?'1':'0').join('');
    if (betaCache.has(support)) return betaCache.get(support);
    const ranks=new Int8Array(256);
    masks.forEach((m,k)=>{
        if (!signs[k]) return;
        for (let s=m;s;s=(s-1)&m) ranks[s]=popcount(s);
    });
    for (let s=1;s<256;s++) {
        for (let bits=s;bits;bits&=bits-1) {
            const removed=bits&-bits;
            ranks[s]=Math.max(ranks[s],ranks[s^removed]);
        }
    }
    // At rank four, beta(M) = sum_S (-1)^|S| rank(S).
    const beta=ranks.reduce((a,r,s)=>a+r*parityOfSize[s],0);
    betaCache.set(support,beta);
    return beta;
}

const data=fs.readFileSync(process.argv[2]);
const rows=data.toString('ascii').trim().split(/\r?\n/);
assert.equal(rows.length,177504);
const seen=new Set(), histogram=Array(9).fill(0), exceptions=[], byBoundedChambers={}, byVertices={};
let essential=0,uniformTypes=0,uniformParents=0;
for (const [i,row] of rows.entries()) {
    assert.match(row,/^[0+-]{70}$/);
    const signs=Array.from(row,c=>c==='0'?0:c==='+'?1:-1);
    const [key,marks]=canonicalize(signs),markings=marks.length;
    assert.ok(!seen.has(key),`Duplicate class at row ${i+1}`);
    seen.add(key);
    histogram[markings]++;
    essential+=markings;
    const beta=boundedChambers(signs);
    byBoundedChambers[beta]=(byBoundedChambers[beta]||0)+markings;
    for (const v of vertexCounts(signs,marks)) byVertices[v]=(byVertices[v]||0)+1;
    const zeros=masks.filter((_,k)=>!signs[k]);
    if (!zeros.length) { uniformParents++; uniformTypes+=markings; }
    if (zeros.length===9 && goldenSupports.has(zeros.join(','))) exceptions.push([i+1,markings]);
    if ((i+1)%25000===0) console.log('Checked',i+1);
}
const real=essential+37830;
const irrational=exceptions.reduce((sum,[,n])=>sum+n,0);
console.log(JSON.stringify({representativesSHA256:crypto.createHash('sha256').update(data).digest('hex'),
    projective:seen.size,histogram,essential,nonessential:37830,real,rational:real-irrational,
    irrationalClasses:exceptions,uniformParents,uniformTypes,essentialByBoundedChambers:byBoundedChambers,
    essentialByFiniteVertices:byVertices},null,2));
