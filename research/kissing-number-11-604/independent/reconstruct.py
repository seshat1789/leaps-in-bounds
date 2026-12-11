"""Reconstruct Appendix B without any coordinate array or published triple list."""
from itertools import combinations, product, permutations
from collections import Counter
import json
from pathlib import Path
p=Path(__file__).parent
pairs=((0,6),(1,4),(2,5),(3,7))
frame=((2,1,2),(2,-2,-1),(1,2,-2))
edges=sorted({tuple(sorted(x)) for i,j in combinations(range(4),2) for x in product(pairs[i],pairs[j])})
triples=sorted({tuple(sorted(x)) for ijk in combinations(range(4),3) for x in product(*[pairs[i] for i in ijk])})
T=[sum(1<<edges.index(e) for e in combinations(t,2)) for t in triples]
def find_layers(left=(1<<24)-1,layer=0):
 if not left:yield layer;return
 edge=left&-left
 for i,t in enumerate(T):
    if t&edge and t&left==t:
        yield from find_layers(left^t,layer|1<<i)
layers=sorted(find_layers())
def select():
 return [x for x in combinations(layers,3) if not(x[0]&x[1] or x[0]&x[2] or x[1]&x[2])]
def pts(choice):
 # Coordinate v=(P+Q sqrt(2))/3, with head/tail separated for E1 and E2.
 z=(0,)*11;points=[]
 def emit(head,tail):
    P=[0]*11;Q=[0]*11
    for i,a in head:P[i]=3*a
    Q[8:]=tail
    points.append((tuple(P),tuple(Q)))
 for i in range(8):
    for s in (-1,1):emit([(i,2*s)],[0]*3)
 supports=[P+Q for P,Q in combinations(pairs,2)]
 supports.extend(t+(k,) for k,l in enumerate(choice,8) for i,t in enumerate(triples) if l>>i&1)
 for b in supports:
    for s in product((-1,1),repeat=4):emit(zip(b,s),[0]*3)
 for pair in pairs:
    for u in frame:
        for i,j,s in product((-1,1),repeat=3):
            emit(zip(pair,(i,j)),[s*c for c in u])
 for u,v in combinations(frame,2):
    for i,j in product((-1,1),repeat=2):
        emit([], [i*x+j*y for x,y in zip(u,v)])
 assert len(points)==len(set(points))==604
 return points
def sign(a,b):
 if not b:return (a>0)-(a<0)
 if not a:return (b>0)-(b<0)
 if (a>0)==(b>0):return 1 if a>0 else -1
 c=a*a-2*b*b
 return ((c>0)-(c<0))*(1 if a>0 else -1)
def gram(x,y):
 P,Q=x;R,S=y
 return (sum(a*b for a,b in zip(P,R))+2*sum(a*b for a,b in zip(Q,S)),
    sum(a*b for a,b in zip(P,S))+sum(a*b for a,b in zip(Q,R)))
def verify(x):
 assert all(gram(v,v)==(36,0) for v in x)
 hist=Counter();classes=Counter();degrees=[0]*604
 for i,v in enumerate(x):
    for j in range(i):
        a,b=gram(v,x[j]);assert sign(a-18,b)<=0
        hist[a,b]+=1
        if (a,b)==(18,0):
            classes[(j>=496,i>=496)]+=1;degrees[i]+=1;degrees[j]+=1
 assert sum(hist.values())==182106
 return {'contacts':hist[18,0],'angles':len(hist),'antipodes':hist[-36,0],'irrational_pairs':sum(c for (a,b),c in hist.items() if b),'part_contacts':{str(k):v for k,v in sorted(classes.items())},'contact_degrees':dict(sorted(Counter(degrees).items())),'gram_histogram':{str(k):v for k,v in sorted(hist.items())}}
if __name__=='__main__':
 choices=select()
 print('layers',len(layers),'unordered disjoint selections',len(choices))
 choice=choices[0];info=verify(pts(choice));print(info)
 info.update(triples=[[t for i,t in enumerate(triples) if l>>i&1] for l in choice],layers=len(layers),unordered_selections=len(choices))
 (p/'reconstruction.json').write_text(json.dumps(info,indent=2))
