"""Independent exact polar census for the fourth Station mixture (standard library)."""
import argparse
from ast import literal_eval
from collections import Counter
from functools import reduce
from hashlib import sha256
from itertools import accumulate, combinations, permutations, product
from math import gcd
from pathlib import Path
import json
import struct
import zipfile

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("archive", nargs="?", type=Path, default=root.parent/"station.npz")
args = parser.parse_args()
assert __debug__, "Run with normal Python assertions enabled"
digest = sha256(args.archive.read_bytes()).hexdigest()
assert digest == "61b3a572ad194a3b97d8bcae8694d57ae676328a81ef0e4db95e57a2c9d44f37"
with zipfile.ZipFile(args.archive) as source:
    data = source.read("config_coefficients.npy")
assert data[:8] == b"\x93NUMPY\x01\x00"
start = 10 + int.from_bytes(data[8:10], "little")
assert literal_eval(data[10:start].decode()) == dict(descr="<i2", fortran_order=False, shape=(3,604,11,2))
archive_rows = list(struct.iter_unpack("<22h",data[start:]))
assert len(archive_rows) == 1812
raw = archive_rows[1208:1704] + archive_rows[496:604]
head = sorted({i for r in raw for i in range(11) if abs(r[2*i]) == 12})
tail = sorted(set(range(11))-set(head))
assert len(head)==8 and len(tail)==3
points = {tuple((r[2*i],r[2*i+1]) for i in head+tail) for r in raw}
assert len(points)==604
H=tuple(range(8)); T=tuple(range(3)); Z=(0,)*3
def unoriented(v):
    return min(tuple(v),tuple(-x for x in v))
pairs=set(); blocks=set(); frame=set(); signed=[(set(),set()) for _ in T]
for p in points:
    assert sum(a*a+2*b*b for a,b in p)==144 and sum(a*b for a,b in p)==0
    assert all(not b for a,b in p[:8])
    for i in H:
        assert p[:i]+((-p[i][0],0),)+p[i+1:] in points
    s=tuple(i for i in H if p[i][0])
    if len(s)==2:
        assert all(b%2==0 for a,b in p[8:])
        pairs.add(s)
        frame.add(unoriented([b//2 for a,b in p[8:]]))
    if len(s)==4:
        blocks.add(s)
    if len(s)==3:
        j,=tuple(j for j in T if p[8+j]!=(0,0))
        signed[j][int(p[8+j][0]>0)].add(s)
F=sorted(frame); P=sorted(pairs)
assert sorted(i for t in P for i in t)==list(H)
assert blocks=={tuple(sorted(a+b)) for a,b in combinations(P,2)}
assert len(F)==3 and all(sum(x*y for x,y in zip(a,b))==(9 if a==b else 0) for a in F for b in F)
# Rebuild the entire source, including both triple layers and every sign.
expected=set()
def row(h,t=Z,q=Z):
    expected.add(tuple((h.get(i,0),0) for i in H)+tuple(zip(t,q)))
for i in H:
    for s in (-12,12):row({i:s})
for block in blocks:
    for s in product((-6,6),repeat=4):row(dict(zip(block,s)))
for j in T:
    for positive,layer in enumerate(signed[j]):
        assert len(layer)==8 and Counter(i for b in layer for i in b)=={i:3 for i in H}
        for b in layer:
            for s in product((-6,6),repeat=3):
                row(dict(zip(b,s)),tuple((12*positive-6)*int(i==j) for i in T))
for pair in P:
    for m in F:
        for a,b,c in product((-1,1),repeat=3):
            row(dict(zip(pair,(6*a,6*b))),q=tuple(2*c*x for x in m))
for m,n in combinations(F,2):
    for a,b in product((-1,1),repeat=2):
        row({},q=tuple(2*(a*x+b*y) for x,y in zip(m,n)))
assert expected==points
assert {s for j in signed for layer in j for s in layer}|{t for b in blocks for t in combinations(b,3)}==set(combinations(H,3))
cuts={'pairs':[(0,7),(1,6),(2,5),(3,4)],'blocks':[(0,1,6,7),(0,2,5,7),(0,3,4,7),(1,2,5,6),(1,3,4,6),(2,3,4,5)],
      'every':[(0,2,7),(0,3,6),(0,4,5),(1,2,6),(1,3,5),(2,3,4)],
      'two':[(0,2,6),(0,3,5),(1,2,5),(1,3,4)],'all':[(0,2,5),(0,3,4),(1,2,4)]}
extra=[(0,1,3),(0,1,7),(2,3),(0,1)]
def subset_mask(S):return sum(1<<j for j in S)
def bag(S):return sum(1<<m for m in set(S))
good={q:bag(subset_mask(t) for t in combinations(H,len(q)) if all(i<=j for i,j in zip(t,q)))
      for q in set(extra).union(*cuts.values())}
triple_blocks={t for b in blocks for t in combinations(b,3)}
def audit_orders(layers):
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
    return dict(orders)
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
    rows=[r(heads([0],2),Z,1),r((3,)*8,(8,0,0),8),r(heads([0,1,2]),(-1,0,0),1)]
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
            if rank==len(holes):break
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
    return vertices


def sign(a,b):
    """Sign of a + b sqrt(2), using only integers."""
    if a==0:return (b>0)-(b<0)
    if b==0 or (a>0)==(b>0):return (a>0)-(a<0)
    return 1 if (a*a>2*b*b)==(a>0) else -1

def product2(x,y):
    a,b=x; c,d=y
    return a*c+2*b*d,a*d+b*c

def score(vertex):
    x,den=vertex[:-1],vertex[-1][0]
    assert den>0 and vertex[-1][1]==0
    values=[]
    for j in range(11):
        group=x[j:8] if j<8 else x[j:]
        values.append(tuple(map(sum,zip(*group))))
    a,b=map(sum,zip(*(product2(v,v) for v in values)))
    return sign(72*a-99*den**2,72*b+32*den**2),values

def intersect(u,v,ds,dt):
    # ds<0<dt. Normalize dt*u - ds*v to a positive rational denominator.
    n=[]
    for x,y in zip(u,v):
        a,b=product2(x,dt); c,d=product2(y,ds)
        n.append((a-c,b-d))
    a,b=n[-1]
    n=[product2(t,(a,-b)) for t in n]
    g=reduce(gcd,(k for t in n for k in t))
    if n[-1][0]<0:g=-g
    return tuple((a//g,b//g) for a,b in n)

def clip(vertices,normal,facet_number):
    height={}
    kept={}; below=[]; above=[]
    # Transpose vertex-by-facet incidences into bitsets to test adjacency:
    # common facets of an edge contain exactly its two endpoints.
    incidence=[0]*facet_number
    for i,(v,active) in enumerate(vertices.items()):
        a,b=map(sum,zip(*((c*x,c*y) for c,(x,y) in zip(normal,v[8:11]))))
        h=(2*b-3*v[-1][0],a)
        height[v]=h
        side=sign(*h)
        if side<=0:kept[v]=active if side else active|(1<<facet_number)
        if side: (below if side<0 else above).append((i,v,active))
        bits=active
        while bits:
            low=bits&-bits
            incidence[low.bit_length()-1]|=1<<i
            bits^=low
    all_indices=(1<<len(vertices))-1
    for i,u,a in below:
        for j,v,b in above:
            common=a&b
            if common.bit_count()<10:continue
            survivors=all_indices^((1<<i)|(1<<j))
            bits=common
            while survivors and bits:
                low=bits&-bits
                survivors &= incidence[low.bit_length()-1]
                bits^=low
            if survivors:continue
            w=intersect(u,v,height[u],height[v])
            assert w not in kept
            kept[w]=common|(1<<facet_number)
    return kept

def chamber(M,kind):
    rational=check_vertices(M,kind)
    vertices={tuple((a,0) for a in v):active for v,active in rational.items()}
    initial=sum(score(v)[0]>=0 for v in vertices)
    if initial:
        facet_number=12+len(inequalities(M,kind))
        for m,n in combinations(M,2):
            s=1 if sum(m)>0 else -1
            t=1 if sum(n)>0 else -1
            normal=list(accumulate(s*x+t*y for x,y in zip(m,n)))
            vertices=clip(vertices,normal,facet_number)
            facet_number+=1
    equality=0
    for vertex in vertices:
        cmp,values=score(vertex)
        assert cmp<=0
        if cmp==0:
            den=vertex[-1][0]
            assert [(12*a,12*b) for a,b in values]==[(4*den,-den)]*8+[(0,3*den)]*3
            equality+=1
    return dict(rational_vertices=len(rational),initial_at_or_above=initial,final_vertices=len(vertices),equal=equality)

def verify_signs():
    # The source was proved invariant under independent head signs above.
    winning=[]
    for signs in product((-1,1),repeat=3):
        contacts=0
        for p in points:
            head_sum=sum(a for a,b in p[:8])
            a=4*head_sum+6*sum(b*s for s,(_,b) in zip(signs,p[8:]))-72
            b=-head_sum+3*sum(c*s for s,(c,_) in zip(signs,p[8:]))
            if sign(a,b)>0:break
            contacts+=(a==b==0)
        else:
            assert contacts==27
            winning.append(signs)
    assert winning==[(-1,1,1),(1,-1,-1)]
    return winning

if __name__=="__main__":
    systems={tuple(frozenset(signed[j][s[j]]) for j in T) for s in product((0,1),repeat=3)}
    report=dict(archive_sha256=digest,source_rows=len(points),tail_columns=tail,
                rank_census=sorted(tuple(sorted(audit_orders(L).items())) for L in systems),
                chambers=[],feasible_tail_signs=verify_signs(),deepest_directions=512,nearest_per_direction=27)
    for M in sorted(frames):
        for kind in range(3):
            entry=dict(frame=M,head_case=kind,**chamber(M,kind))
            print(json.dumps(entry),flush=True)
            report["chambers"].append(entry)
    assert sum(c["equal"] for c in report["chambers"])==3
    (root/"chamber-receipt.json").write_text(json.dumps(report,indent=2)+"\n")
