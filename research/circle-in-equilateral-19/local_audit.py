"""Replay the nineteen-center LOCAL certificate, using only weights.json.

python local_audit.py [weights.json]

All geometric comparisons use outward integer interval arithmetic. Exact zeros
are distinguished from small nonzeros by an algebraic-integer norm bound.
The six permutations and cell labels in the output use zero-based indices.
"""
import json
import sys
from itertools import combinations, permutations
from math import isqrt
from pathlib import Path


S = 327680
UNIT = 1 << 512
SITES = tuple(range(1,20))
FIXED = {7,13,17}
MOVING = tuple(i for i in SITES if i not in FIXED)
AXES = range(3)


def check(test, detail):
    if not test:
        raise ValueError(detail)


class Band:
    """Closed interval [lo/UNIT,hi/UNIT]."""
    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    @staticmethod
    def lift(x):
        return x if isinstance(x,Band) else Band(x*UNIT,x*UNIT)

    def __add__(self, other):
        o=self.lift(other)
        return Band(self.lo+o.lo,self.hi+o.hi)

    __radd__=__add__

    def __neg__(self):
        return Band(-self.hi,-self.lo)

    def __sub__(self, other):
        return self + (-self.lift(other))

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        o=self.lift(other)
        products=[x*y for x in (self.lo,self.hi) for y in (o.lo,o.hi)]
        return Band(min(products)//UNIT,-((-max(products))//UNIT))

    __rmul__=__mul__


def isolated_parameters():
    # B=2b solves B³−9B²+14B+8=0. On [2.6,2.8] the derivative is negative.
    # The upper row and the two pairs of intermediate sites use T=3t>0,
    # with T²=9+18B−3B². In particular B,T are algebraic integers.
    lo,hi=13*UNIT//5,14*UNIT//5+1
    def numerator(x):
        return ((x-9*UNIT)*x+14*UNIT**2)*x+8*UNIT**3
    check(numerator(lo)>0>numerator(hi) and 3*hi*hi-18*lo*UNIT+14*UNIT**2<0,"root isolation")
    while hi-lo>1:
        mid=(lo+hi)//2
        if numerator(mid)>0:
            lo=mid
        else:
            hi=mid
    B=Band(lo,hi)
    rad=9+18*B-3*B*B
    check(rad.lo>0,"positive root")
    T=Band(isqrt(rad.lo*UNIT),isqrt(rad.hi*UNIT)+1)
    return B,T


def certified_sign(value):
    """Called only for the integral expressions bounded in coordinates()."""
    if value.lo>0:
        return 1
    if value.hi<0:
        return -1
    # A nonzero algebraic integer of degree ≤6 whose conjugates have
    # absolute value <2^46 has magnitude >2^(-230), by its integer norm.
    check(max(-value.lo,value.hi)<(UNIT>>230), "undecided sign")
    return 0


def nearest(num, den):
    check(den.lo>0,"nonpositive denominator")
    guess=(2*num.lo+den.lo)//(2*den.lo)
    check((2*num-(2*guess-1)*den).lo>0 and ((2*guess+1)*den-2*num).lo>0,
          "nearest integer not isolated")
    return guess


def coordinates():
    # Cartesian coordinates are stored as (X,Z)=D*(x,y/√3). The base
    # endpoints are ±a, where a=(9+T)/6. U represents D*a.
    B,T=isolated_parameters()
    D=144*T
    U=24*T*(9+T)
    zero=Band.lift(0)
    pts={13:(-U,zero),9:(-72*T*B,zero),5:(zero,zero),15:(72*T*B,zero),17:(U,zero)}
    for row in ((10,6,4,16),(1,18,2),(8,19),(7,)):
        n=len(row)-1
        for j,i in enumerate(row):
            pts[i]=(72*(2*j-n)*T,U-72*n*T)
    # Each intermediate site bisects two base sites horizontally. Subtract
    # the squared base-contact equation from its squared upper-row contact
    # equation to solve linearly for its height. All contacts and their
    # complementary inequalities are tested independently below.
    for left,right,x,z in [(12,3,36*T*B,36-36*B+12*T*T),
                            (11,14,12*T*(9+T)+36*T*B,12*T*(T+B-3))]:
        pts[left],pts[right]=(-x,z),(x,z)
    check(set(pts)==set(SITES),"figure labels")
    v={i:(2*z,U+x-z,U-x-z) for i,(x,z) in pts.items()}
    # Proof of the height bound used by certified_sign: every conjugate of
    # B has modulus ≤15 by Cauchy's bound. Even using 24 gives |T|<47 by
    # its quadratic equation. The displayed formulas then give
    # |D|<2^13, |U|<2^16 and |X|,|Z|<2^18. Thus |v_t|<2^20,
    # |Σ(v_i−v_j)²−2D²|<2^46. Cell-face tests S*v_t−face*2U and
    # zero-wall and sum tests likewise have all conjugates below 2^46.
    # This reasoning requires only degree ≤6, not irreducibility.
    edges=[]
    wall=[]
    expected_walls=({5,9,13,15,17},{1,7,8,10,13},{2,7,16,17,19})
    for i in SITES:
        check(certified_sign(sum(v[i])-2*U)==0,("plane",i))
        for a,w in enumerate(v[i]):
            sign=certified_sign(w)
            check(sign>=0 and (sign==0)==(i in expected_walls[a]),("wall",i,a))
            if sign==0 and i in MOVING:
                wall.append((i,a))
    expected=set()
    rows=[(10,6,4,16),(1,18,2),(8,19),(7,)]
    for row in rows:
        expected.update(tuple(sorted(pair)) for pair in zip(row,row[1:]))
    for row,upper in zip(rows,rows[1:]):
        for k,i in enumerate(upper):
            expected.update(tuple(sorted((i,j))) for j in row[k:k+2])
    for i,neighbors in ((11,(13,9,10)),(12,(9,5,6)),(3,(5,15,4)),(14,(15,17,16))):
        expected.update(tuple(sorted((i,j))) for j in neighbors)
    for i,j in combinations(SITES,2):
        diff=[x-y for x,y in zip(v[i],v[j])]
        sign=certified_sign(sum(d*d for d in diff)-2*D*D)
        check(sign>=0 and (sign==0)==((i,j) in expected),("separation",i,j))
        if sign==0:
            edges.append((i,j,tuple(nearest(10000*d,D) for d in diff)))
    cells=[(a,b,n-a-b) for n in (4,3) for a in range(n+1) for b in range(n+1-a)]
    maps=[]
    for perm in permutations(AXES):
        mapping={}
        for i in SITES:
            p=[S*v[i][t] for t in perm]
            ix=[j for j,c in enumerate(cells) if all(
                certified_sign(x-2*U*(S//5)*m)>=0 and certified_sign(2*U*(S//5)*(m+1)-x)>=0
                for x,m in zip(p,c))]
            check(len(ix)==1 and ix[0] not in mapping,("cell",i,perm,ix))
            mapping[ix[0]]=[i,[nearest(x,2*U) for x in p]]
        maps.append({"permutation":perm,"cells":mapping})
    # A displacement from a rounded reference of ≤339 gives Dmax<340;
    # this checker takes Dmax≤340 directly as its local hypothesis.
    # At contact, the assumed separation gives
    # 10000 (u_i−u_j)·(δ_i−δ_j) ≥ −10000*||δ_i−δ_j||²/(2ρ).
    # Three coordinates of sum zero and |δ_i−δ_j|∞≤2Dmax imply squared
    # norm ≤8Dmax² and L1 norm ≤4Dmax. Rounding each contact component
    # to nearest integer costs another 2Dmax. Here ρ=S*D/(2U).
    check((220*S*D-2*S*D-40000*340*2*U).lo>0,"insufficient contact slack")
    return edges,wall,maps


def audit_weights(weights,edges,walls):
    check(type(weights) is list and len(weights)==96,"expected 96 rows")
    row_no=0
    least=10**9
    for i in MOVING:
        for a in AXES:
            for direction in (-1,1):
                row=weights[row_no]
                check(type(row) is list and len(row)==len(edges)+len(walls)
                      and all(type(w) is int and w>=0 for w in row),("row format",row_no))
                # Suppose direction*δ_ia = Dmax>0. Every true contact
                # form is >−220Dmax and each active wall form is ≥0.
                # Add 10⁹ times the signed objective to this weighted sum.
                coeff={j:[0,0,0] for j in SITES}
                coeff[i][a]=10**9*direction
                for (u,v,vector),w in zip(edges,row):
                    for t,z in enumerate(vector):
                        coeff[u][t]+=w*z
                        coeff[v][t]-=w*z
                for (j,t),w in zip(walls,row[len(edges):]):
                    coeff[j][t]+=w
                # Supremum of c·δ on |δ_t|≤Dmax and Σδ_t=0 is exactly
                # Dmax*(max(c)−min(c)): subtract the median coefficient.
                # Corner displacements vanish and contribute nothing.
                residual=sum(max(coeff[j])-min(coeff[j]) for j in MOVING)
                margin=10**9-220*sum(row[:len(edges)])-residual
                check(margin>0,("unproved signed displacement",i,a,direction,margin))
                least=min(least,margin)
                row_no+=1
    # Dmax=0 fixes the entire arrangement. Its contact pairs attain
    # the conjectured comparison threshold, excluding strict improvement.
    check(bool(edges),"zero-displacement contradiction needs a contact")
    return least


def main():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("weights.json")
    edges,walls,maps=coordinates()
    margin=audit_weights(json.loads(path.read_text(encoding="utf-8")),edges,walls)
    print(json.dumps({"contact_rows":edges,"wall_rows":walls,"sharp_maps":maps,
                      "tested_pairs":171,"signed_local_bounds":96,"least_margin":margin},
                     sort_keys=True))


if __name__=="__main__":
    main()
