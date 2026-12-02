"""Verify the obstruction equations and rational charts for the five incidence cores."""
from functools import reduce
from itertools import combinations
from pathlib import Path
import json
import sympy as sp

x, y = sp.symbols('x y')

def cross(a, b):
    return tuple(sp.expand(a[(i+1)%3]*b[(i+2)%3] - a[(i+2)%3]*b[(i+1)%3]) for i in range(3))

def bracket(p, q, r):
    return sp.factor(sum(a*b for a,b in zip(cross(p,q),r)))

def intersection(points, a, b):
    raw = cross(cross(*(points[i] for i in a)), cross(*(points[i] for i in b)))
    assert any(raw)
    factor = reduce(sp.gcd, raw)
    p = tuple(sp.cancel(v/factor) for v in raw)
    assert all(sp.denom(v)==1 for v in p)
    assert all(sp.expand(factor*w - v)==0 for w,v in zip(p,raw))
    return p

def put_frame(labels):
    return dict(zip(labels, [(1,0,0),(0,1,0),(0,0,1),(1,1,1)]))

def forced(points, steps):
    for k,a,b in steps:
        points[k]=intersection(points,a,b)

def verify():
    fano=put_frame((0,1,2,3))
    forced(fano, [(4,(0,1),(2,3)),(5,(0,2),(1,3)),(6,(1,2),(0,3))])
    assert abs(bracket(fano[4],fano[5],fano[6]))==2

    eight=put_frame((0,1,2,3))
    eight[4]=(x,0,1)
    forced(eight, [(6,(0,3),(1,4)),(7,(1,2),(3,4)),(5,(1,3),(2,6))])
    assert sp.cancel(bracket(eight[0],eight[5],eight[7])/(x*x-x+1)) in (-1,1)
    assert sp.discriminant(x*x-x+1,x) == -3

    rows = json.loads((Path(__file__).parent/'nine-cores.json').read_text())
    frame = (0,1,3,6)
    for j, triplets in enumerate(rows):
        rich = set(map(tuple,triplets))
        assert not set(combinations(frame,3)) & rich
        p=put_frame(frame)
        p[5]=(0,1,y)
        if j<2:
            p[2]=intersection(p,(0,1),(3,6))
            p[4]=(1,0,x)
            if j==0:
                forced(p,[(7,(1,4),(5,6)),(8,(0,5),(2,7))])
            else:
                forced(p,[(7,(2,4),(5,6)),(8,(0,5),(1,7))])
        else:
            p[2]=(1,x,0)
            forced(p,[(4,(0,3),(2,6)),(7,(1,6),(4,5)),(8,(0,7),(2,5))])
        minors = {t:bracket(*(p[i] for i in t)) for t in combinations(range(9),3)}
        equations = [minors[t] for t in rich if minors[t]!=0]
        if j<2:
            # x=0 identifies point 4 with point 0, forbidden in a simple realization.
            eq = x+y-2 if j==0 else x*y-x+y*y-y+1
            assert len(equations)==1 and sp.cancel(equations[0]/(x*eq)) in (-1,1)
            if j==0:
                parameter={y:2-x}
            else:
                assert eq.subs(y,1)==1
                parameter={x:-(y*y-y+1)/(y-1)}
        else:
            assert not equations
            parameter={}
        identically_zero={t for t,val in minors.items() if sp.cancel(val.subs(parameter))==0}
        assert identically_zero==rich
        print(f'Nine-point core {j+1}: {len(equations)} residual equations, all 84 brackets checked.')
    print('Fano and eight-point obstructions checked.')

if __name__=='__main__':
    verify()
