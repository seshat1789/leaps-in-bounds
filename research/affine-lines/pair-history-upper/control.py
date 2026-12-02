"""Independent exact geometric control on rational secant arrangements."""
import itertools,math,json,sys
from collections import defaultdict,Counter
from pathlib import Path
from bounds import stats,T
def cp(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def prim(a):
 g=math.gcd(*a)
 if not g:return None
 g*=next(1 if x>0 else -1 for x in a if x)
 return tuple(x//g for x in a)
def sgn(t):return (t>0)-(t<0)
def cmp(a,b,c):return sgn(dot(cp(a,b),c))
I=range(9);pairs=list(itertools.combinations(I,2))
def audit(P):
 lines={prim(cp(P[i],P[j])) for i,j in pairs};maps=defaultdict(set)
 vertices=set()
 for L in lines:
  points={prim(cp(L,M)) for M in lines if M!=L}
  vertices.update(points-set(map(prim,P)))
  for v in points:
   y=next(p for p in P if not dot(L,p) and prim(p)!=v)
   scale=1+max(abs(dot(M,y)) for M in lines)
   for dir in [-1,1]:
    for speed in [1,2]:
     x=tuple(t*scale*speed+dir*b for t,b in zip(v,y));x=prim(x)
     assert x not in P and not dot(L,x)
     w=tuple(cmp(P[i],P[j],x) for i,j in pairs)
     if next(s for s in w if s)<0:x=tuple(-t for t in x);w=tuple(-t for t in w)
     maps[L,w].add(x)
 extras=[(2,1,7),(4,-3,11)]
 checks=Counter();H=B=0
 for L in lines:
  on=[(a,list(xs)) for (M,a),xs in maps.items() if L==M]
  for a,X in on:
   for b,Y in on:
    x=X[0]
    baseline=next(p for p in P if not dot(L,p))
    A=[p for p in P if not dot(L,p) and cp(p,x)!=(0,0,0)][0]
    normcp=lambda v:tuple(cmp(x,p,v) for p in P+extras)
    old=normcp(A);rays={old,tuple(-s for s in old)}
    for y in Y[:3]:
     if prim(x)==prim(y):continue
     v=normcp(y);assert v in rays
     checks['equal' if a==b else 'distinct']+=1
    if a==b:continue
    H+=1;free=0;forced=False
    for i in I:
     row1=tuple(cmp(P[i],P[j],x) for j in I if j!=i);row2=tuple(cmp(P[i],P[j],Y[0]) for j in I if j!=i)
     same=row1==row2 or row1==tuple(-t for t in row2)
     if same and 0 not in row1:free+=1
     if not same and cmp(P[i],x,Y[0]):forced=True
    assert forced
    B+=free
 pat=bytes(48 if not cmp(P[i],P[j],P[k]) else 49 for i,j,k in T)
 l,v,h,b=stats(pat);assert l==len(lines) and v<=len(vertices) and h<=H and b<=B
 return dict(lines=l,vertexLower=v,vertices=len(vertices),pairLower=h,pairs=H,agreementLower=b,agreement=B,tests=checks)
parents=[[(i,i*i,1) for i in I],[(i%3,i//3,1) for i in I],[(i,0,1) for i in range(8)]+[(0,1,1)]]
result=[audit(p) for p in parents]
(Path(sys.argv[1]) if len(sys.argv)>1 else Path('geometric-control.json')).write_text(json.dumps(result,indent=2)+'\n');print(result)

