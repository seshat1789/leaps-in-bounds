"""Verify the local displacement certificate using exact arithmetic."""
import construction
from pathlib import Path
from fractions import Fraction
import json

WEIGHT = 10**17
MAG = 10**8
V = 4661012155825700
S = 335544320
R = 67108864

def check(ok,*detail):
    if not ok: raise ValueError(detail)

def system(core):
    ids=sorted(set(core['wall_axes'])-{3,5,6})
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

def radii(n):
    return [0]+[0 if i in (3,5,6) else (n.get(i,n[0]))for i in range(1,19)]
def evaluate(core,data,rad):
    ids=sorted(set(core['wall_axes'])-{3,5,6})
    rows,count,targets=system(core)
    slack=[(rad[i]+rad[j])*(MAG*(rad[i]+rad[j])+3*R) for i,j,c in core['contacts']]
    result=[]
    for index,(f,w) in enumerate(zip(targets,data)):
        check(type(w) is list and len(w)==len(rows) and all(type(x) is int and x>=0 for x in w),'weights',index)
        residual=[WEIGHT*c + sum(a*b for a,b in zip(w,col)) for c,col in zip(f,zip(*rows))]
        numerator=sum(s*u for s,u in zip(slack,w))+R*sum(abs(x)*rad[ids[k//2]] for k,x in enumerate(residual))
        result.append((numerator+R*WEIGHT-1)//(R*WEIGHT))
    return {i:max(result[6*j:6*j+6])for j,i in enumerate(ids)}

RAD=radii({0:2000,2:30000,12:30000,15:30000})

def certified():
    core=construction.verify(R,MAG)
    lo,hi=map(Fraction,core['center_triangle_side_interval'])
    check(2<lo<hi<5 and R*R<V<(S/hi)**2<(S/lo)**2<V+1,'metric')
    # Compare with the symmetric construction of Melissen and Schuur.
    # gap = 1/L - (9-sqrt(33))/16. Square positive quantities only.
    a=9+16*(Fraction("0.00000040594")-1/hi)
    b=9+16*(Fraction("0.00000040595")-1/lo)
    check(0<a<b and a*a<33<b*b,'competitor gap')
    check(core['grid_sum']==S and core['contact_scale']==MAG,'scale')
    fixed={3,5,6}
    check(all(set(core['wall_axes'][i])==w for i,w in [(3,{1,2}),(5,{0,1}),(6,{0,2})]), 'vertices')
    for v in fixed:
        check(any(v in (i,j) and (i not in fixed or j not in fixed)
                  for i,j,_ in core['contacts']), 'vertex needs a contact',v)
    check(len(core['reference_shapes'])==6 and all(len(r['cells'])==18 for r in core['reference_shapes']), 'full templates')
    data=json.loads(Path(__file__).with_name('weights.json').read_bytes())
    return core,verify_weights(core,data)

def verify_weights(core,data):
    rows,count,targets=system(core)
    check(count==26 and len(rows)==34 and type(data) is list and len(data)==len(targets)==90, 'shape')
    out=evaluate(core,data,RAD)
    check(all(x<RAD[i] for i,x in out.items()),'failed contraction',out)
    return dict(directions=90,ceilings=out)


if __name__=='__main__':
    print(json.dumps(certified()[1]))
