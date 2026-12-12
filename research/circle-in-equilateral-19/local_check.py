"""Verify the local displacement certificate using exact arithmetic."""
import algebra
from pathlib import Path
from fractions import Fraction
import json

WEIGHT = 10**9
SLACK = 220
V = 4308784949
S = 327680
R = 65536

def check(ok,*detail):
    if not ok: raise ValueError(detail)

def system(core):
    ids=sorted(set(core['wall_axes'])-{7,13,17})
    n=2*len(ids)
    def row(i,t):
        r=[0]*n
        if i in ids:
            j=2*ids.index(i)
            if t==2:r[j]=r[j+1]=-1
            else:r[j+t]=1
        return r
    rows=[]
    for i,j,c in core['contacts']:
        r=[0]*n
        for t in range(3):
            r=[cur+c[t]*(x-y) for cur,x,y in zip(r,row(i,t),row(j,t))]
        rows.append(r)
    count=len(rows)
    rows.extend(row(i,t) for i in ids for t in core['wall_axes'][i])
    targets=[[s*x for x in row(i,t)] for i in ids for t in range(3) for s in (-1,1)]
    return rows,count,targets

def verify(data, core):
    lo,hi=map(Fraction,core['center_triangle_side_interval'])
    check(2<lo<hi<5 and 65536**2<V<(S/hi)**2<=(S/lo)**2<V+1,'scale')
    check(40000*340+6*R<=SLACK*R,'slack')
    check(all(set(core['wall_axes'][i])==w for i,w in [(7,{1,2}),(13,{0,1}),(17,{0,2})]), 'vertices')
    fixed={7,13,17}
    for v in fixed:
        check(any(v in (i,j) and (i not in fixed or j not in fixed)
                  for i,j,_ in core['contacts']), 'vertex needs a contact',v)
    check(len(core['reference_shapes'])==6 and all(len(r['cells'])==19 for r in core['reference_shapes']), 'full templates')
    rows,count,targets=system(core)
    check(count>0 and type(data) is list and len(data)==len(targets)==96,'target count')
    worst=0
    for index,(f,w) in enumerate(zip(targets,data)):
        check(type(w) is list and len(w)==len(rows) and all(type(x) is int and x>=0 for x in w),'weights',index)
        residual=[WEIGHT*c + sum(a*b for a,b in zip(w,col)) for c,col in zip(f,zip(*rows))]
        limit=SLACK*sum(w[:count])+sum(abs(x) for x in residual)
        check(limit<WEIGHT,'no contraction',index,limit)
        worst=max(worst,limit)
    return dict(contacts=count,walls=len(rows)-count,directions=len(targets),
                max_numerator=worst,denominator=WEIGHT)

def certified():
    core=algebra.verify()
    data=json.loads(Path(__file__).with_name('weights.json').read_bytes())
    return core,verify(data,core)

if __name__=='__main__':
    print(json.dumps(certified()[1],indent=2))
