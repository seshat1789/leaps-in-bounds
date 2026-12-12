"""Verify an exact realization of the t22a contacts in contacts.md.

The base endpoints are (-L/2,0),(L/2,0). There are four triangular
lattice rows down from the apex. Extending the same lattice one more
row gives sites 14,16,21 at abscissae -2,0,2 and height h. Put site
20 one unit directly below 16. The two base points that touch 20
then have abscissae ±s, where s² = 1-(h-1)². Site 2 is the upper
intersection of the unit circles about the left endpoint and (-s,0).
Its abscissa is their midpoint. Site 1 is its reflection.

This leaves one scalar condition: the squared distance from 2 to 14
must equal one. The reflected contact 1--21 follows at the same root.
Opposite signs and continuity prove existence; global uniqueness of the
root and optimality against other packings are outside this certificate.
Sites 3 and 5 are chosen strictly clear of all the other sites and walls.

Run python frame.py. All interval endpoints are rational. Square roots
are enclosed using integer square roots and outward dyadic rounding.
"""
import json
from fractions import Fraction as F
from itertools import combinations
from math import isqrt


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


class Interval:
    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(hi) if hi is not None else self.lo
        check(self.lo <= self.hi, "reversed interval")

    @staticmethod
    def lift(x):
        return x if isinstance(x, Interval) else Interval(x)

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __add__(self, other):
        other = self.lift(other)
        return Interval(self.lo+other.lo, self.hi+other.hi)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-self.lift(other))

    def __rsub__(self, other):
        return self.lift(other) + (-self)

    def __mul__(self, other):
        other = self.lift(other)
        products = [x*y for x in (self.lo,self.hi) for y in (other.lo,other.hi)]
        return Interval(min(products), max(products))

    __rmul__ = __mul__

    def sqrt(self):
        check(self.lo > 0, "radical not certified positive")
        scale = 1 << 180
        def lower(x):
            return isqrt((x.numerator * scale**2) // x.denominator)
        return Interval(F(lower(self.lo), scale), F(lower(self.hi)+1, scale))

    def sign(self):
        check(self.hi < 0 or self.lo > 0, "unresolved endpoint sign")
        return 1 if self.lo > 0 else -1


HALF = F(1,2)
ROOT3 = Interval(3).sqrt()
ROWS = ((17,), (15,6), (4,8,11), (18,19,7,13))
EXPECTED = {
    (6,15),(4,8),(8,11),(18,19),(7,19),(7,13),(15,17),(6,17),
    (4,15),(8,15),(6,8),(6,11),(4,18),(4,19),(8,19),(7,8),
    (7,11),(11,13),(14,18),(16,19),(7,16),(13,21),(2,14),
    (16,20),(1,21),(2,22),(2,9),(9,20),(10,20),(1,10),(1,12)
}
WALLS = ({22,9,10,12}, {17,15,4,18,14,22}, {17,6,11,13,21,12})


def positions(L):
    top = ROOT3 * HALF
    a = L * HALF
    p = {}
    for n, ids in enumerate(ROWS):
        for j, i in enumerate(ids):
            p[i] = (Interval(j - n*HALF), top*(L-n))
    h = top*(L-4)
    for x, i in ((-2,14),(0,16),(2,21)):
        p[i] = (Interval(x), h)
    y = h-1
    s = (1-y*y).sqrt()
    gap = (a-s)*HALF
    check(gap.lo > 0 and y.lo > 0, "bottom chain order")
    rise = (1-gap*gap).sqrt()
    p[22], p[9], p[10], p[12] = [(x,Interval(0)) for x in (-a,-s,s,a)]
    x = (a+s)*HALF
    p[2], p[20], p[1] = (-x,rise), (Interval(0),y), (x,rise)
    p[3], p[5] = (Interval(-1),Interval(F(5,4))), (Interval(1),Interval(F(5,4)))
    return p


def squared(p,q):
    x, y = p[0]-q[0], p[1]-q[1]
    return x*x+y*y


def residual(L):
    p = positions(L)
    return squared(p[2],p[14])-1


def bracket():
    lo, hi = F("5.57"), F("5.58")
    positions(Interval(lo,hi))  # every radical stays positive throughout
    sign = residual(Interval(lo)).sign()
    check(residual(Interval(hi)).sign() == -sign, "no sign change")
    for _ in range(56):
        mid = (lo+hi)/2
        if residual(Interval(mid)).sign() == sign:
            lo = mid
        else:
            hi = mid
    return lo, hi


def verify():
    lo, hi = bracket()
    L = Interval(lo,hi)
    p = positions(L)
    check(set(p) == set(range(1,23)), "site count")
    # Derive the exact bonds from unit horizontal and equilateral offsets
    # of the lattice, the circle constructions above, and the closure.
    lattice = (*ROWS,(14,None,16,None,21))
    edges = set()
    def edge(i,j):
        if i is not None and j is not None:
            edges.add(tuple(sorted((i,j))))
    for row in lattice:
        for i,j in zip(row,row[1:]):
            edge(i,j)
    for upper, lower in zip(lattice,lattice[1:]):
        for k,i in enumerate(upper):
            edge(i,lower[k])
            edge(i,lower[k+1])
    for i,j in zip((22,2,9,20,10,1),(2,9,20,10,1,12)):
        edge(i,j)
    edge(16,20)
    edge(2,14)
    edge(1,21)
    check(edges == EXPECTED and len(edges) == 31, "bond transcription")
    for i,j in combinations(sorted(p),2):
        val = squared(p[i],p[j])-1
        if (i,j) in edges:
            check(val.lo <= 0 <= val.hi, ("bond identity inconsistent",i,j))
        else:
            check(val.lo > 0, ("nonbond not strictly separated",i,j))
    # Every asserted wall identity is either the explicitly zero base
    # ordinate, an endpoint, or an end of an apex lattice row.
    base = {22,9,10,12}
    left = {row[0] for row in lattice} | {22}
    right = {row[-1] for row in lattice} | {12}
    check((base,left,right) == WALLS, "wall transcription")
    for i,(x,y) in p.items():
        sides = (y, ROOT3*(L*HALF+x)-y, ROOT3*(L*HALF-x)-y)
        for k,v in enumerate(sides):
            if i in WALLS[k]:
                check(v.lo <= 0 <= v.hi, ("wall identity inconsistent",i,k))
            else:
                check(v.lo > 0, ("unproved wall clearance",i,k))
    return {
        "unit_separation_triangle_side_open": [str(lo),str(hi)],
        "unit_triangle_separation_open": [str(1/hi),str(1/lo)],
        "pairs_checked": 231, "unit_contacts": len(edges),
        "wall_incidences": sum(map(len,WALLS)),
        "loose_sites_cartesian_from_base_midpoint": {"3":["-1","5/4"],"5":["1","5/4"]},
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
