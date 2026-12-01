// Count orbits of the line selected as infinity for each projective rank-3 type.
// Input: the real rank-3 OM(3,9) catalog of Fukuda, Miyata and Moriyama.
// Uses only the cyclic pencils implied by contraction plus signed chirotope tests.
const fs = require('node:fs');


const assert = require('node:assert/strict');

const n = Number(process.argv[2]);
const vertices = Array.from({length: n}, (_, i) => i);
const triples = [];
for (let c = 2; c < n; c++)
    for (let b = 1; b < c; b++)
        for (let a = 0; a < b; a++) triples.push([a,b,c]);
function offset(a,b,c) { return n*n*a + n*b + c; }
function decode(line) {
    assert.equal(line.length, triples.length);
    const chi = new Int8Array(n**3);
    triples.forEach(([a,b,c], i) => {
        const s = '+-0'.indexOf(line[i]);
        if (s < 0) throw Error('Invalid sign');
        const z = [1,-1,0][s];
        chi[offset(a,b,c)] = chi[offset(b,c,a)] = chi[offset(c,a,b)] = z;
        chi[offset(a,c,b)] = chi[offset(b,a,c)] = chi[offset(c,b,a)] = -z;
    });
    return chi;
}

function pencil(p, chi) {
    const sign = (i,j) => chi[offset(p,i,j)];
    const groups = [];
    for (const i of vertices) {
        if (i === p) continue;
        const parallel = groups.find(g => sign(g[0],i) === 0);
        if (parallel) parallel.push(i);
        else groups.push([i]);
    }
    // Orient every other direction into the same open half-plane from the first.
    // In that half-plane the sign of a determinant orders the two directions.
    const first = groups.shift();
    const anchor = first[0];
    groups.sort(([i],[j]) => -sign(anchor,i) * sign(anchor,j) * sign(i,j));
    groups.unshift(first);
    return groups;
}

function permute(a, visit, at=0) {
    if (at === a.length) return visit(a);
    for (let j = at; j < a.length; j++) {
        [a[at],a[j]] = [a[j],a[at]];
        permute(a, visit, at+1);
        [a[at],a[j]] = [a[j],a[at]];
    }
}
const factorial = [1,1,2,6,24,120,720,5040,40320];

function countOrbits(chi) {
    const pencils = vertices.map(p => pencil(p,chi));
    const profile = pencils.map(gs => gs.map(g => g.length).sort().join(''));
    // Prefer a pencil with few available targets and few internal permutations.
    const work = pencils.map((gs,p) => gs.length < 3 ? Infinity :
        gs.length * gs.reduce((a,g) => a*factorial[g.length],1) *
        profile.filter(v => v === profile[p]).length);
    const p = work.indexOf(Math.min(...work));
    if (!Number.isFinite(work[p])) throw Error('No pencil with three directions');
    const source = pencils[p], k = source.length;
    const [a,b,c] = source.slice(0,3).map(g => g[0]);
    const image = new Int8Array(n);
    const orientation = new Int8Array(n);
    const parent = vertices.slice();
    function find(i) {
        while (parent[i] !== i) i = parent[i];
        return i;
    }
    let order = 0; const actions = [];
    function accept() {
        // The global sign is absorbable in the nine individual signs in odd rank.
        // On the anchor pencil, ratios r(i,j) must equal s[p]*s[i]*s[j].
        const ratio = (i,j) =>
            chi[offset(p,i,j)] * chi[offset(image[p],image[i],image[j])];
        const sp = ratio(a,b)*ratio(a,c)*ratio(b,c);
        orientation[p] = sp;
        orientation[a] = 1;
        for (const g of source.slice(1))
            for (const i of g) orientation[i] = sp*ratio(a,i);
        for (const i of source[0])
            orientation[i] = sp*orientation[b]*ratio(b,i);
        // A common sign remains on the eight indices outside p. It must agree
        // across every nonzero triple avoiding p; it cancels on triples using p.
        let offSign = 0;
        for (const [i,j,h] of triples) {
            const s = chi[offset(i,j,h)], t = chi[offset(image[i],image[j],image[h])];
            if (!s || !t) {
                if (s !== t) return;
                continue;
            }
            const value = s*t*orientation[i]*orientation[j]*orientation[h];
            if (i===p || j===p || h===p) {
                if (value !== 1) return;
            } else if (offSign && value !== offSign) return;
            else offSign = value;
        }
        order++;
        const multipliers = offSign ? [offSign] : [1,-1];
        for (const other of multipliers) {
            let code = '';
            for (const i of vertices) {
                const flip = orientation[i] * (i===p ? 1 : other);
                code += String.fromCharCode(65 + image[i] + (flip<0 ? n : 0));
            }
            actions.push(code);
        }
        for (const i of vertices) parent[find(i)] = find(image[i]);
    }
    for (const q of vertices) {
        if (profile[p] !== profile[q]) continue;
        image[p] = q;
        const target = pencils[q];
        for (let shift = 0; shift < k; shift++) for (const direction of [1,-1]) {
            const match = source.map((_,j) => target[(shift+direction*j+k)%k]);
            if (source.some((g,j) => g.length !== match[j].length)) continue;
            const ambiguous = [];
            let possible = true;
            for (let j = 0; j < k; j++) {
                if (source[j].length > 1) { ambiguous.push(j); continue; }
                const i = source[j][0], v = match[j][0];
                if (profile[i] !== profile[v]) { possible = false; break; }
                image[i] = v;
            }
            if (!possible) continue;
            function assign(t) {
                if (t === ambiguous.length) return accept();
                const j = ambiguous[t], src = source[j];
                permute(match[j].slice(), dest => {
                    for (let h=0;h<src.length;h++) {
                        if (profile[src[h]] !== profile[dest[h]]) return;
                        image[src[h]] = dest[h];
                    }
                    assign(t+1);
                });
            }
            assign(0);
        }
    }
    if (!order) throw Error('Lost identity');
    return [order,actions];
}

// Save only nontrivial signed actions. All other parents require no correction.
const [input,output] = process.argv.slice(3);
const fsrows=fs.readFileSync(input,'ascii').trim().split(/\r?\n/);
const out=[];
for(let i=0;i<fsrows.length;i++){
    const [order,actions]=countOrbits(decode(fsrows[i]));
    if(actions.length===1)continue;
    if(!actions.includes(vertices.map(i=>String.fromCharCode(65+i)).join('')))throw Error('Missing identity');
    out.push([i,order,actions.join(',')].join(' '));
}
fs.writeFileSync(output,out.join('\n')+'\n');
console.log(input,fsrows.length,'parent rows;',out.length,'symmetry corrections');
