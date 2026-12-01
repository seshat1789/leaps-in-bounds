"""Canonicalize a ten-vertex zero-triple hypergraph by individualization/refinement."""
import collections,itertools,json,random,struct,sys,time
from pathlib import Path
TRIPS=list(itertools.combinations(range(10),3))
INDEX={t:i for i,t in enumerate(TRIPS)}
OLD=[(a,b,c) for c in range(2,9) for b in range(1,c) for a in range(b)]
PAIRS=[(a,b,9) for b in range(1,9) for a in range(b)]

def canon(edges):
    E=set(edges);inc=[[] for _ in range(10)]
    for a,b,c in E:
        inc[a].append((b,c));inc[b].append((a,c));inc[c].append((a,b))
    def twins(i,j):
        return all(tuple(sorted((j if a==i else i if a==j else a,j if b==i else i if b==j else b,j if c==i else i if c==j else c))) in E for a,b,c in E if i in (a,b,c) or j in (a,b,c))
    twin=[next((j for j in range(i) if twins(i,j)),i) for i in range(10)]
    def refine(labels):
        while True:
            keys=[(labels[i],tuple(sorted((min(labels[a],labels[b]),max(labels[a],labels[b])) for a,b in inc[i]))) for i in range(10)]
            table={key:i for i,key in enumerate(sorted(set(keys)))}
            second=tuple(table[k] for k in keys)
            if len(set(labels))==len(table):return second
            labels=second
    best=None; reference=None; links=list(range(10))
    def root(i):
        while links[i]!=i:
            links[i]=links[links[i]];i=links[i]
        return i
    def merge(a,b):links[root(a)]=root(b)
    def accept(labels):
        nonlocal best,reference,links
        order=sorted(range(10),key=labels.__getitem__)
        ind=[0]*10
        for i,j in enumerate(order):ind[j]=i
        code=sum(1<<INDEX[tuple(sorted((ind[a],ind[b],ind[c])))] for a,b,c in E)
        if best is None or code<best:
            best=code;reference=order;links=list(range(10))
            for i,j in enumerate(twin):merge(i,j)
        elif code==best:
            for i,j in zip(reference,order):merge(i,j)
    def recurse(labels):
        col=refine(labels)
        groups=collections.defaultdict(list)
        for i,c in enumerate(col):groups[c].append(i)
        branches=[]
        for c,group in groups.items():
            reps={twin[i]:i for i in group}
            if len(reps)>1:branches.append((len(reps),c,tuple(reps.values())))
        if not branches:
            accept(col)
            return
        _,_,candidates=min(branches)
        for selected in candidates:
            recurse(tuple(2*v+int(i==selected) for i,v in enumerate(col)))
    recurse(tuple(map(len,inc)))
    masks=collections.Counter()
    for pos,i in enumerate(reference):masks[root(i)]+=1<<pos
    return best,[masks[root(i)] for i in range(10)]

