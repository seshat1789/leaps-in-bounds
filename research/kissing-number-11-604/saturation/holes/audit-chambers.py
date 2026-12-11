"""Independent exact reconstruction from Baker's source, rank audit, and polar vertex census."""
from collections import Counter
from functools import reduce
from hashlib import sha256
from itertools import accumulate,combinations,permutations,product
from math import gcd
from pathlib import Path
import json

root=Path(__file__).resolve().parent
raw=(root.parents[1]/'source/einstein604-d11-N604.json').read_bytes()
assert sha256(raw).hexdigest()=='25b0cd72351462ee3f74d10621212735d91d94161b8757c405b83e406786b6e6'
coords=json.loads(raw)['scaledPointsZSqrt2']
points={tuple(tuple(c) for c in r) for r in coords}
assert len(points)==len(coords)==604
assert all(len(p)==11 and all(q==0 for _,q in p[:8]) for p in points)
assert all(sum(a*a+2*b*b for a,b in p)==36 and sum(a*b for a,b in p)==0 for p in points)
Z=(0,)*3;H=tuple(range(8));T=tuple(range(3))
pairs=set();blocks=set();layers=[set() for _ in T];frame=set()
def unoriented(v):
    return min(tuple(v),tuple(-x for x in v))
for p in points:
    support=tuple(j for j in H if p[j][0])
    if len(support)==2:
        pairs.add(support)
        frame.add(unoriented([c[1] for c in p[8:]]))
    if len(support)==4:blocks.add(support)
    if len(support)==3:
        j,=tuple(j for j in T if p[8+j]!=(0,0))
        layers[j].add(support)
assert [len(x) for x in [pairs,frame,blocks,*layers]]==[4,3,6,8,8,8]
F=sorted(frame)
P=sorted(pairs)
assert sorted(j for pair in P for j in pair)==list(H)
assert blocks=={tuple(sorted(a+b)) for a,b in combinations(P,2)}
for L in layers:assert Counter(j for s in L for j in s)=={k:3 for k in H}
# Reconstruct each of the 604 full signed rows, not just the cuts used in the proof.
actual=set()
def addrow(h,tail,z):
    actual.add(tuple((h.get(i,0),0) for i in H)+tuple(zip(tail,z)))
for i in H:
    for s in [-6,6]:addrow({i:s},Z,Z)
for b in blocks:
    for s in product([-3,3],repeat=4):addrow(dict(zip(b,s)),Z,Z)
for k,L in enumerate(layers):
    for b in L:
        for s in product([-3,3],repeat=4):
            addrow(dict(zip(b,s[:3])),tuple(s[3]*int(j==k) for j in T),Z)
for pair in P:
    for v in F:
        for a,b,c in product([-1,1],repeat=3):
            addrow(dict(zip(pair,[3*a,3*b])),Z,tuple(c*t for t in v))
for a,b in combinations(F,2):
    for e,f in product([-1,1],repeat=2):addrow({},Z,tuple(e*x+f*y for x,y in zip(a,b)))
assert actual==points

cuts={'pairs':[(0,7),(1,6),(2,5),(3,4)],'blocks':[(0,1,6,7),(0,2,5,7),(0,3,4,7),(1,2,5,6),(1,3,4,6),(2,3,4,5)],
      'every':[(0,2,7),(0,3,6),(0,4,5),(1,2,6),(1,3,5),(2,3,4)],
      'two':[(0,2,6),(0,3,5),(1,2,5),(1,3,4)],'all':[(0,2,5),(0,3,4),(1,2,4)]}
extra=[(0,1,3),(0,1,7),(2,3),(0,1)]
def subset_mask(S):return sum(1<<j for j in S)
def bag(S):return sum(1<<m for m in set(S))
good={q:bag(subset_mask(t) for t in combinations(H,len(q)) if all(i<=j for i,j in zip(t,q)))
      for q in set(extra).union(*cuts.values())}
triple_blocks={t for b in blocks for t in combinations(b,3)}
orders=Counter()
for rank in permutations(H):
    def symbols(B):return bag(subset_mask(rank[j] for j in b) for b in B)
    A=symbols(P);B=symbols(blocks);L=[symbols(layer) for layer in layers]
    allL=L[0]|L[1]|L[2]
    for q in cuts['pairs']:assert A&good[q]
    for q in cuts['blocks']:assert B&good[q]
    assert good[(0,1,3)]&(allL|symbols(triple_blocks))
    for group,n in [('all',1),('two',2),('every',3)]:
        for q in cuts[group]:
            assert sum(bool(s&good[q]) for s in L)>=n
    if good[(0,1)]&A:kind=0
    else:
        assert all(good[(0,1,7)]&s for s in L)
        if good[(2,3)]&A:kind=1
        else:
            kind=2
            assert good[(0,1,3)]&allL
    orders[kind]+=1
assert sum(orders.values())==40320
frames=Counter()
for order in permutations(T):
    for signs in product([-1,1],repeat=3):
        M=tuple(sorted(unoriented([signs[j]*r[order[j]] for j in T]) for r in F))
        frames[M]+=1
assert len(frames)==4 and sum(frames.values())==48
assert 24**2<2*17**2

def inequalities(M,kind):
    def r(c,t,b):return tuple(accumulate(c))+tuple(accumulate(t))+(-b,)
    def heads(indices,scale=1):return tuple(scale*int(i in indices) for i in H)
    rows=[r(heads([0],2),Z,1),r((3,)*8,(8,0,0),8)]
    for q in reversed(cuts['blocks']+[(0,1,3)]):rows.append(r(heads(q),Z,1))
    for name,j in [('all',2),('two',1),('every',0)]:
        for q in reversed(cuts[name]):rows.append(r(heads(q),tuple(int(j==k) for k in T),1))
    for a,b in combinations(M,2):
        for e,f in product([-1,1],repeat=2):
            rows.append(r((0,)*8,tuple(24*(e*x+f*y) for x,y in zip(a,b)),51))
    pairs2=list(reversed(cuts['pairs']))
    if kind==0:pairs2.append((0,1))
    else:
        rows.append(r(heads((0,1,7)),(1,0,0),1))
        if kind==1:pairs2.append((2,3))
        else:rows.append(r(heads((0,1,3)),(0,0,1),1))
    for q in pairs2:
        for m in reversed(M):
            for e in [-1,1]:
                rows.append(r(heads(q,51),tuple(24*e*x for x in m),51))
    return list(dict.fromkeys(rows))

def check_vertices(M,kind):
    D=11
    facets=[tuple(-int(i==j) for j in range(D))+(0,) for i in range(D)]
    # Sum of gaps = y1+z1 <= 1/2+1; the upper simplex facet is redundant.
    facets.append((2,)*D+(-3,))
    vertices={(0,)*D+(1,):(1<<D)-1}
    for j in range(D):vertices[tuple(3*int(i==j) for i in range(D))+(2,)]=((1<<(D+1))-1)^(1<<j)
    cache={}
    def adjacent(mask):
        if mask in cache:return cache[mask]
        holes=[j for j in range(D) if mask>>j&1==0]
        eq=[[r[j] for j in holes] for i,r in enumerate(facets[D:],D) if mask>>i&1]
        rank=0
        for k in range(len(holes)):
            pivot=next((i for i in range(rank,len(eq)) if eq[i][k]),None)
            if pivot is None:continue
            eq[pivot],eq[rank]=eq[rank],eq[pivot]
            v=eq[rank]
            for i in range(rank+1,len(eq)):
                u=eq[i]
                if u[k]:
                    g=gcd(v[k],u[k]);a=v[k]//g;b=u[k]//g
                    eq[i]=[a*x-b*y for x,y in zip(u,v)]
            rank+=1
            if rank==len(holes)-1:break
        cache[mask]=rank==len(holes)-1
        return cache[mask]
    for r in inequalities(M,kind):
        new={};below=[];above=[];bit=1<<len(facets)
        for v,a in vertices.items():
            s=sum(x*y for x,y in zip(r,v))
            if s<=0:new[v]=a if s else a|bit
            if s<0:below.append((v,a,s))
            if s>0:above.append((v,a,s))
        for u,a,s in below:
            for w,b,t in above:
                mask=a&b
                if mask.bit_count()<10 or not adjacent(mask):continue
                n=tuple(t*i-s*j for i,j in zip(u,w));g=reduce(gcd,n)
                v=tuple(i//g for i in n)
                assert v not in new
                new[v]=mask|bit
        vertices=new;facets.append(r)
    equal=[]
    for v in vertices:
        numerical=[sum(v[j:8]) for j in range(8)]+[sum(v[j:11]) for j in range(8,11)]
        score=4*sum(x*x for x in numerical)-3*v[-1]**2
        assert score<=0
        if score==0:equal.append(v)
    assert equal==[(0,0,1)+(0,)*8+(2,)]
    return len(vertices)

if __name__=='__main__':
    result={'rawRows':len(actual),'headOrdersByKind':dict(orders),'chambers':[]}
    for M,mult in sorted(frames.items()):
        v=[check_vertices(M,k) for k in range(3)]
        result['chambers'].append({'frame':M,'signedTailMaps':mult,'verticesByHeadKind':v})
        print(v,flush=True)
    observed={}
    for triple in combinations(H,3):
        for signs in product([-1,1],repeat=3):
            # x_i=sign_i/2 on the triple, unit centers (P+Q sqrt2)/6, tails zero.
            inner12=[sum(p[i][0]*s for i,s in zip(triple,signs)) for p in points]
            if max(inner12)<=6:
                observed[triple]=observed.get(triple,0)+1
                assert inner12.count(6)==51
    assert len(observed)==8 and set(observed.values())=={8}
    result.update(signedHoles=sum(observed.values()),extremalSupports=sorted(observed),contactsPerHole=51)
    (root/'audit-chambers.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
