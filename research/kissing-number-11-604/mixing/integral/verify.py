"""Check integral-head possibilities, the 604 witness, and a sharp local singleton mixture."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json

root=Path(__file__).resolve().parent
data=(root.parents[1]/'source/einstein604-d11-N604.json').read_bytes()
assert sha256(data).hexdigest()=='25b0cd72351462ee3f74d10621212735d91d94161b8757c405b83e406786b6e6'
rows={tuple(map(tuple,r)) for r in json.loads(data)['scaledPointsZSqrt2']}
core={r for r in rows if all(b==0 for a,b in r)}
assert len(core)==496 and len(rows)==604
def gram(r,s,D):
    a=b=0
    for (x,y),(u,v) in zip(r,s):
        a+=x*u+D*y*v
        b+=x*v+y*u
    return a,b
def sign(a,b,D):
    if not b:return (a>0)-(a<0)
    if not a:return (b>0)-(b<0)
    if (a>0)==(b>0):return 1 if a>0 else -1
    c=a*a-D*b*b
    return ((c>0)-(c<0))*(1 if a>0 else -1)
assert all(gram(r,r,2)==(36,0) for r in rows)
for r,s in combinations(rows,2):
    a,b=gram(r,s,2);assert sign(a-18,b,2)<=0
assert all(row[i][1]==0 and row[i][0]%3==0 for row in rows for i in range(8))
supports=Counter(tuple(i for i,(a,b) in enumerate(r) if a) for r in core)
axes=set();head=[];layers=[[],[],[]]
for s,n in supports.items():
    if len(s)==1:
        assert n==2 and {(tuple((v if i==s[0] else 0,0) for i in range(11))) for v in [-6,6]}<=core
        axes.add(s[0]);continue
    assert len(s)==4 and n==16
    for pat in product([-3,3],repeat=4):
        m=dict(zip(s,pat));assert tuple((m.get(i,0),0) for i in range(11)) in core
    if max(s)<8:head.append(set(s))
    else:
        assert s[2]<8
        layers[s[-1]-8].append(set(s[:3]))
assert axes==set(range(8)) and len(head)==6 and list(map(len,layers))==[8]*3
feasible={}
for k in range(5):
    for S in combinations(range(8),k):
        if any(len(set(S)&b)>2 for b in head):continue
        caps=tuple(min(2-len(set(S)&t) for t in L) for L in layers)
        if min(caps)<0 or sum(x*x for x in caps)<4-k:continue
        feasible[S]=caps
counts=Counter(map(len,feasible))
assert counts=={0:1,1:8,2:4} and all(c==(1,1,1) for h,c in feasible.items() if h)
pairlist=sorted(s for s in feasible if len(s)==2)
assert sorted(i for s in pairlist for i in s)==list(range(8))
# The local mixture uses coordinates (a+b sqrt(6))/3 on the norm-two scale.
local=set();p,q=pairlist[0]
for s in product([-1,1],repeat=3):
    if s[0]*s[1]*s[2]==1:
        for g in [-1,1]:
            local.add(tuple((3*g*int(i==p),0) for i in range(8))+tuple((3*x,0) for x in s))
    else:
        for u,v in product([-1,1],repeat=2):
            local.add(tuple((3*(u*int(i==p)+v*int(i==q)),0) for i in range(8))+tuple((0,x) for x in s))
assert len(local)==24
assert all(gram(r,r,6)==(36,0) for r in local)
for r in local:
    for s in core|local:
        if r==s:continue
        a,b=gram(r,s,6);assert sign(a-18,b,6)<=0
result={'sourceSha256':sha256(data).hexdigest(),'headSupportCounts':dict(counts),'eligiblePairs':pairlist,
        'fixedSize':len(core),'attainedAdditions':len(rows)-len(core),'allOriginalPairs':len(rows)*(len(rows)-1)//2,
        'mixedBlock':len(local),'mixedBlockSingletons':8,'mixedBlockTwoHead':16}
print(json.dumps(result))
(root/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
