"""Verify the local displacement certificate using exact arithmetic."""
import construction
from pathlib import Path
from fractions import Fraction
import json

WEIGHT = 10**17
MAG = 10**8
V = 5020197434
S = 327680
R = 65536

def check(ok,*detail):
    if not ok: raise ValueError(detail)

def system(core):
    ids=sorted(set(core['wall_axes'])-{0,1,2})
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


SLACK=920000

def check_rows(core,data):
    rows,count,targets=system(core)
    check(count==20 and len(rows)==27 and type(data) is list and len(data)==len(targets)==72,'weights shape')
    worst=0
    for index,(f,w) in enumerate(zip(targets,data)):
        check(type(w) is list and len(w)==len(rows) and all(type(x) is int and x>=0 for x in w),'weights',index)
        residual=[WEIGHT*c + sum(a*b for a,b in zip(w,col)) for c,col in zip(f,zip(*rows))]
        numerator=SLACK*sum(w[:count])+sum(map(abs,residual))
        check(numerator<WEIGHT,'no contraction',index,numerator)
        worst=max(worst,numerator)
    return dict(max_numerator=worst,denominator=WEIGHT,directions=len(targets))


def overlap(shapes):
    groups=[{tuple(p) for i,p in z['cells'].values() if i>=3} for z in shapes]
    check(len(groups)==12 and all(len(q)==12 for q in groups),'template shape')
    top=max(len(g&h)for j,g in enumerate(groups)for h in groups[:j])
    check(top<=8,'overlap too high',top)
    return top


def certified():
    cores=construction.verify(R,MAG)
    data=json.loads(Path(__file__).with_name('weights.json').read_bytes())
    check(type(data) is list and len(data)==len(cores)==2,'frame count')
    check(cores[0]['center_triangle_side_interval']==cores[1]['center_triangle_side_interval'],'side interval')
    check(4*MAG*150+6*R<=SLACK*R,'slack')
    stats=[]
    fixed={0,1,2}
    for core,w in zip(cores,data):
        lo,hi=map(Fraction,core['center_triangle_side_interval'])
        check(2<lo<hi<5 and R*R<V<(S/hi)**2<(S/lo)**2<V+1,'metric')
        check(core['grid_sum']==S and core['contact_scale']==MAG,'scale')
        check(all(set(core['wall_axes'][i])==z for i,z in [(0,{0,1}),(1,{1,2}),(2,{0,2})]), 'vertices')
        for v in fixed:
            check(any(v in (i,j) and (i not in fixed or j not in fixed)
                      for i,j,_ in core['contacts']), 'vertex needs a contact',v)
        check(len(core['reference_shapes'])==6 and all(len(r['cells'])==15 for r in core['reference_shapes']), 'full templates')
        stats.append(check_rows(core,w))
    shapes=[z for core in cores for z in core['reference_shapes']]
    return shapes,dict(frames=stats,max_overlap=overlap(shapes))


if __name__=='__main__':
    print(json.dumps(certified()[1]))
