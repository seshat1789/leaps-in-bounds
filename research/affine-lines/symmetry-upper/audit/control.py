"""Audit signed reinsertion on every horizon-fixing symmetry of realizable FMM nine-parents."""
import itertools,json
from collections import Counter
from pathlib import Path
w=Path(__file__).resolve().parent
import sys
cache=Path(sys.argv[1])
N=9
I=tuple(range(N))
T=sorted(itertools.combinations(I,3),key=lambda tr:tr[::-1])
ix={t:i for i,t in enumerate(T)}
def rank(rows):
    echelon={}
    for v in rows:
        while v and v.bit_length() in echelon:v^=echelon[v.bit_length()]
        if v:echelon[v.bit_length()]=v
    return len(echelon)
def orient(q):return (-1)**sum(a>b for a,b in itertools.combinations(q,2))
from functools import lru_cache
@lru_cache(maxsize=16384)
def action(p):
    mat=[tuple(p[i] for i in t) for t in T]
    return [ix[tuple(sorted(t))] for t in mat],[orient(t) for t in mat]
acts={int(i):a.split(',') for i,g,a in map(str.split,(cache/'positive-actions.txt').open())}
stats=Counter()
for idx,line in enumerate((cache/'positive-parents.txt').open()):
    if idx not in acts:continue
    W=[{'-':-1,'0':0,'+':1}[s] for s in line.strip()]
    def chi(a,b,c):
        if len({a,b,c})<3:return 0
        q=a,b,c
        return W[ix[tuple(sorted(q))]]*orient(q)
    for code in acts[idx]:
        p=tuple((ord(c)-65)%N for c in code)
        if p==I or not any(p[i]==i for i in I):continue
        sq=all(p[p[i]]==i for i in I)
        perm,parity=action(p)
        signs=[1 if ord(c)-65<N else -1 for c in code]
        # Determine parity convention using the first basis and verify every bracket.
        b=next(j for j,s in enumerate(W) if s)
        a,c,d=T[b]
        global_sign=W[b]*W[perm[b]]*parity[b]*signs[a]*signs[c]*signs[d]
        signs=[e*global_sign for e in signs]
        assert all(W[j]==W[perm[j]]*parity[j]*signs[a]*signs[b]*signs[c] for j,(a,b,c) in enumerate(T))
        for x in I:
            if x==p[x] or (not sq and p[p[x]]==x):continue
            z=p.index(x); old=set(I)-{x,z}
            bases=[sum(1<<i for i in q) for q in itertools.combinations(old,3) if W[ix[tuple(sorted(q))]]]
            # Test connectedness by basis exchanges, independently of gauge rank.
            linked={next(iter(old))}
            exchanges={a^b for a,b in itertools.combinations(bases,2) if (a^b).bit_count()==2}
            for _ in old:
                for mask in exchanges:
                    pair={i for i in old if mask>>i&1}
                    if pair&linked:linked|=pair
            if linked!=old:stats['excludedDisconnected']+=1;continue
            assert rank(bases)==len(old)
            g=signs.copy();g[z]=1;g[x]=signs[x]*signs[z]
            adapted=[s*(signs[z] if x in t else 1) for s,t in zip(W,T)]
            if not sq:
                unknown=set(range(len(T)));free=[]
                while unknown:
                    j=next(iter(unknown));orb=[]
                    while j in unknown:
                        orb.append(j);unknown.remove(j);j=perm[j]
                    anchors=[j for j in orb if x not in T[j]]
                    if not anchors:free.append(orb);continue
                    k=anchors[0];v=adapted[k]
                    for _ in orb:
                        a,b,c=T[k];v*=parity[k]*g[a]*g[b]*g[c];k=perm[k]
                        assert v==adapted[k]
                assert len(free)<=1 and (not free or (len(free[0])==1 and set(T[free[0][0]])=={x,z,p[x]}))
                stats['longExceptionalTriple' if free else 'longDetermined']+=1
            else:
                assert g[x]==1 and any(p[i]!=i for i in old)
                for a,b in itertools.combinations(old,2):
                    j=ix[tuple(sorted((z,a,b)))];A,B,C=T[j]
                    assert adapted[perm[j]]==adapted[j]*parity[j]*g[A]*g[B]*g[C]
                inds=sorted(old);cov=tuple(chi(z,i,x) for i in inds)
                directions={tuple(s*chi(z,i,a) for i in inds) for a in inds for s in [-1,1]}
                states=set(directions)
                for v in directions:
                    for side in (-1,1):
                        seed=next(i for i,c in zip(inds,v) if c)
                        sol=tuple(c or side*chi(z,i,seed) for i,c in zip(inds,v))
                        states.add(sol)
                assert cov in states and len(states)<=4*len(old)
                stats['involutionCovectors']+=1
stats['symmetricParentRecords']=len(acts)
assert stats == json.loads((w/'control.json').read_text())
print(stats)
