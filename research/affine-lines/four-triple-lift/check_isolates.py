"""Check isolate-support formulas on explicit integer configurations in RP²."""
from itertools import combinations
from collections import Counter,defaultdict
from math import gcd
from functools import reduce
from random import Random
from pathlib import Path
import json
from isolate_counts import cells,histories
def point(v):
    d=reduce(gcd,v)
    if not d:raise ValueError('zero homogeneous cross product')
    if next(x for x in v if x)<0:d=-d
    return tuple(x//d for x in v)
def cross(u,v):return point((u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]))
def configuration(groups,n,seed):
    rng=Random(seed);pts=[]
    for size in groups:
        a,b,c,d=[rng.randrange(1,1000000000) for _ in range(4)]
        for i in range(size):
            t=rng.randrange(1,1000000);pts.append((a+b*t,c+d*t,1))
    while len(pts)<n:pts.append((rng.randrange(1,1000000000),rng.randrange(1,1000000000),1))
    return pts
def check(pts):
    n=len(pts);join=defaultdict(set)
    for i,j in combinations(range(n),2):join[cross(pts[i],pts[j])].update([i,j])
    old=set(pts);through=defaultdict(set);on=defaultdict(set)
    for a,b in combinations(join,2):
        v=cross(a,b);through[v].update((a,b));on[a].add(v);on[b].add(v)
    isolates=set(range(n))-set().union(*(s for s in join.values() if len(s)>2))
    E=Counter();V=Counter()
    for a,inc in join.items():E[frozenset(inc&isolates)]+=len(on[a])
    for v,lines in through.items():
        if v in old:continue
        support=frozenset(isolates&set().union(*(join[a] for a in lines)))
        if support:assert len(lines)==2
        V[support]+=1
    e=sum(E.values());v=sum(V.values());f=1-len(through)+e
    Q=sum(map(len,join.values()));h=len(isolates)
    predicted=cells(n,h,e,v,len(join),Q)
    for i in range(min(h,4)+1):
        for chosen in combinations(isolates,i):
            s=frozenset(chosen);assert predicted[i]==(E[s]+V[s],V[s])
    if n==11:
        one,two=histories(h,f,e,v,len(join),Q);actual=Counter({(h+2,1,1):f*f})
        sets=set(E)|set(V)
        for a in sets:
            x=E[a]+V[a]
            actual[h+1-len(a),0,1]+=f*x
            actual[h+1-len(a),1,0]+=f*x
            for b in sets:actual[h-len(a|b),0,0]+=x*(E[b]+V[b])-(V[a] if a==b else 0)
        assert two==actual
    # If two distinct old exterior vertices lie on a line with an old isolate,
    # then that isolate is already in one of their defining secant supports.
    for i in isolates:
        ext=[]
        for v,lines in through.items():
            if v not in old and all(i not in join[a] for a in lines):ext.append(cross(pts[i],v))
        assert len(set(ext))==len(ext)
    return dict(n=n,h=h,lines=len(join),faces=f,edges=e,external_vertices=sum(V.values()))
if __name__=='__main__':
    out=[]
    for j,g in enumerate(([3,4,4],[3,3,4],[3,3,3],[4,4],[3,4],[3,3],[5],[4],[3],[])):
        pts=configuration(g,11,1905+j)
        out.append(check(pts))
        pts.append((7193894567+61*j,78302134621-73*j,1));out.append(check(pts))
    print(json.dumps(out))

