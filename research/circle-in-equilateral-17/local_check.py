"""Integer proof of the three local exclusions for 17 centers.
See PROOF.md for the implication from real displacements to the linear system.
This module is independent of the numerical optimizer used to find multipliers.
"""
from itertools import combinations, permutations
from math import isqrt
from pathlib import Path
import json

S = 327680
R = 65536
WEIGHT = 10**9
CORNERS = (0, 4, 14)
LABELS = [(i,j,n-i-j) for n in (4,3) for i in range(n+1) for j in range(n+1-i)]
PERMS = list(permutations(range(3)))

def check(ok, *msg):
    if not ok:
        raise ValueError(msg)

# Unit-separation triples, each coordinate in thirds, (a+b*sqrt(3))/3.
Z,O,T = (0,0),(3,0),(6,0)
U,W,L = (3,3),(6,3),(9,3)
F,G,H = (0,1),(3,1),(6,1)
C = {0:(Z,Z,L), 1:(Z,O,W), 3:(Z,W,O), 4:(Z,L,Z),
     5:(O,Z,W), 8:(O,W,Z), 9:(U,Z,T), 10:(U,O,O), 11:(U,T,Z),
     12:(W,Z,O), 13:(W,O,Z), 14:(L,Z,Z), 16:(F,G,H),
     17:(F,H,G), 19:(G,F,H), 20:(G,G,G), 21:(G,H,F)}
B = dict(C)
del B[16]
B[2] = (Z,T,U)
A = dict(B)
del A[9], A[19]
A[6] = (O,O,U)
CORES = [A,B,C]

def sub(x,y):
    return x[0]-y[0],x[1]-y[1]

def pos(a,b):
    # a+b*sqrt(3) >= 0
    return (a>=0 and (b>=0 or a*a>=3*b*b)) or (b>0 and 3*b*b>=a*a)

def nearest(a,b,den):
    # nearest integer to (a+b*sqrt(3))/den
    r = isqrt(12*b*b)
    n = (2*a+den+(r if b>=0 else -r-1))//(2*den)
    check(pos(2*a-(2*n-1)*den,2*b) and pos((2*n+1)*den-2*a,-2*b),'rounding')
    return n

def centers(core, perm):
    out={}
    for i,p in core.items():
        check(tuple(map(sum,zip(*p)))==L,'sum',i)
        n=LABELS.index(tuple(LABELS[i][t] for t in perm))
        out[n]=[]
        for t in perm:
            a,b=p[t]
            check(pos(a,b),'negative coordinate')
            # S times coordinate divided by 3+sqrt(3)
            x,y=S*(3*a-3*b),S*(3*b-a)
            lo=LABELS[i][t]*R
            check(pos(x-18*lo,y) and pos(18*(lo+R)-x,-y),'cell',i,t)
            out[n].append(nearest(x,y,18))
        out[n]=tuple(out[n])
    for i in CORNERS:
        check(out[i]==tuple(S if b==4 else 0 for b in LABELS[i]),'fixed corner',i)
    return out

def contacts(core):
    for i,j in combinations(sorted(core),2):
        delta=[sub(u,v) for u,v in zip(core[i],core[j])]
        u=sum(a*a+3*b*b for a,b in delta)-18
        v=sum(2*a*b for a,b in delta)
        check(pos(u,v),'separation',i,j)
        if u==v==0:
            yield i,j,tuple(nearest(10000*a,10000*b,3) for a,b in delta)

def system(core):
    ids=sorted(set(core)-set(CORNERS))
    n=2*len(ids)
    def row(i,t):
        r=[0]*n
        if i in ids:
            j=2*ids.index(i)
            if t==2:r[j]=r[j+1]=-1
            else:r[j+t]=1
        return r
    rows=[]
    for i,j,c in contacts(core):
        r=[0]*n
        for t in range(3):
            r=[cur+c[t]*(x-y) for cur,x,y in zip(r,row(i,t),row(j,t))]
        rows.append(r)
    count=len(rows)
    rows.extend(row(i,t) for i in ids for t in range(3) if core[i][t]==Z)
    targets=[[s*x for x in row(i,t)] for i in ids for t in range(3) for s in (-1,1)]
    return rows,count,targets

def verify(data):
    check(type(data) is list and len(data)==3,'expected three cores')
    # rho^2 = S^2 (2-sqrt(3))/6, rho > 69000.
    check(pos(2*S*S-6*69000**2,-S*S),'rho')
    check(40000*1700 + 6*69000 < 1000*69000,'quadratic error')
    stats=[]
    for core,weights in zip(CORES,data):
        for perm in PERMS:centers(core,perm)
        rows,count,targets=system(core)
        check(count>0 and type(weights) is list and len(weights)==len(targets),'wrong target count')
        worst=0
        for index,(f,w) in enumerate(zip(targets,weights)):
            check(type(w) is list and len(w)==len(rows) and all(type(x) is int and x>=0 for x in w),'weights',index)
            # If r_j dot x >= -1000D for contacts and >=0 for walls,
            # bound WEIGHT*f dot x via the residual r = WEIGHT*f + sum w_j r_j.
            residual=[WEIGHT*c + sum(a*b for a,b in zip(w,col)) for c,col in zip(f,zip(*rows))]
            limit=1000*sum(w[:count])+sum(abs(x) for x in residual)
            check(limit<WEIGHT,'no contraction',index,limit)
            worst=max(worst,limit)
        stats.append(dict(points=len(core),contacts=count,walls=len(rows)-count,
                          directions=len(targets),max_numerator=worst,denominator=WEIGHT))
    return stats

if __name__=='__main__':
    print(json.dumps(verify(json.loads(Path(__file__).with_name('weights.json').read_bytes())),indent=2))
