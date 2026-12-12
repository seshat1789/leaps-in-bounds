"""Audit the local implications used by independent.py, from Cartesian contacts.

Run python local_audit.py [weights.json]. Only integer arithmetic is used.
The three corner cells are fixed in independent.start(); the six reflected
and rotated copies are permutations of the three displacement coordinates.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

from independent import (AXES, CELLS, CORNERS, PERMS, R, S, add, compare_zero,
                         floor_surd_over, mul, reference_shapes, require, scale, start)


def difference(a, b):
    return add(a, scale(-1, b))


def nearest(q, divisor):
    rounded = floor_surd_over(add(scale(2, q), (divisor, 0)), 2 * divisor)
    error = difference(scale(2, q), (2 * divisor * rounded, 0))
    require(compare_zero(add((divisor, 0), error)) > 0 and
            compare_zero(difference((divisor, 0), error)) > 0, "rounding error >= 1/2")
    return rounded


def cartesian_figures():
    # Coordinates are doubled. Each pair (u,v) encodes u+v sqrt(3).
    # Construct C by reflection of its right half plus the vertical axis.
    right = [
        ((3, 1), (0, 0)), ((1, 1), (0, 0)), ((1, 0), (1, 0)),
        ((2, 1), (0, 1)), ((2, 0), (1, 1)), ((2, 0), (3, 1)),
        ((1, 0), (3, 2))]
    center = [((0, 0), (1, 1)), ((0, 0), (3, 1)), ((0, 0), (3, 3))]
    c = set(center + right + [(scale(-1,x), y) for x,y in right])
    b = c.copy()
    b.remove(((-1, 0), (1, 0)))
    b.add(((1, -1), (0, 0)))
    a = b.copy()
    a.remove(((-2, 0), (1, 1)))
    a.remove(((-2, 0), (3, 1)))
    a.add(((0, -1), (0, 1)))
    return a,b,c


def faces(point):
    # Return SIX times the physical sum-plane coordinates
    # (2y/sqrt(3), L/2+x-y/sqrt(3), L/2-x-y/sqrt(3)).
    twice_x, twice_y = point
    v = mul((0, 1), twice_y)
    middle = difference((9, 3), v)
    return (scale(2, v), add(middle, scale(3, twice_x)), difference(middle, scale(3, twice_x)))


def link(figure, shapes):
    physical = {}
    seen = [set() for _ in PERMS]
    for point in figure:
        triple = faces(point)
        require(add(add(triple[0],triple[1]),triple[2]) == (18, 6), "wrong physical scale")
        # S/(6L) = S(3-sqrt(3))/36.
        grid36 = [scale(S, mul(v, (3, -1))) for v in triple]
        for j,perm in enumerate(PERMS):
            q = [grid36[t] for t in perm]
            possible = [i for i in CELLS if all(
                compare_zero(difference(q[t],(36*start(i)[t],0))) >= 0 and
                compare_zero(difference((36*start(i)[3+t],0),q[t])) >= 0 for t in AXES)]
            require(len(possible)==1, ("ambiguous cell",point,perm))
            i, = possible
            require(i not in seen[j], "two centers in one cell")
            seen[j].add(i)
            require(shapes[j].get(i) == tuple(nearest(v,36) for v in q),
                    ("global/local center mismatch",point,i,perm))
            if j == 0:
                require(perm == (0,1,2), "unexpected axis order")
                physical[i] = point,triple
                if i in CORNERS:
                    require(all(q[t]==(36*start(i)[t],0) for t in AXES),"moving corner")
    require(all(s==set(ref) for s,ref in zip(seen,shapes)), "wrong reference support")
    require(set(CORNERS)<=set(physical), "missing fixed corner")
    return physical


def local_system(points):
    free = sorted(set(points)-set(CORNERS))
    n = 2*len(free)
    def project(terms):
        # If d=(u,v,-u-v), then c.d = (c0-c2)u + (c1-c2)v.
        out = []
        for i in free:
            a,b,c = terms.get(i,(0,0,0))
            out.extend((a-c,b-c))
        require(len(out)==n, "wrong displacement dimension")
        return out

    rows = []
    for i,j in combinations(sorted(points),2):
        (x,f),(y,g) = points[i],points[j]
        dx,dy = (difference(u,v) for u,v in zip(x,y))
        length = add(mul(dx,dx),mul(dy,dy))
        require(compare_zero(difference(length,(4,0)))>=0, ("reference collision",i,j))
        if length == (4,0):  # actual Cartesian separation is exactly one
            delta = [difference(u,v) for u,v in zip(f,g)]
            sq = (0,0)
            for d in delta:
                sq = add(sq,mul(d,d))
            require(sq == (72,0), "contact scale mismatch")
            coeff = [nearest(scale(10000,d),6) for d in delta]
            rows.append(project({i:coeff,j:[-a for a in coeff]}))
    contact_count = len(rows)
    targets = []
    for i in free:
        for t in AXES:
            normal = project({i:tuple(int(j==t) for j in AXES)})
            if points[i][1][t] == (0,0):
                rows.append(normal)
            targets.extend(([-a for a in normal],normal))
    return rows,contact_count,targets


def audit(weights):
    # d denotes grid displacement from the exact reference, D its max
    # absolute coordinate over all points. The global radius is rounded by
    # <1/2 and each global leaf allows 1699, hence D<1700.
    # A contact with physical difference c has grid difference rho*c,
    # rho=S/L. Strict separation gives 2rho*c.delta > -|delta|².
    # Every delta has sum zero and all components <=2D in absolute value.
    # Up to sign/order its absolute entries are p,q,p+q; hence its sum
    # of squares is <=2(p+q)²<=8D². Rounding each 10000*c coefficient
    # costs at most 3D. Thus the integer contact row has dot product
    # >= -(40000*1700/rho+3)D >= -1000D. Active wall rows have cost zero.
    require(R==65536 and S==5*R, "unexpected grid scale")
    require(compare_zero(difference((S,0), scale(69000,(3,1))))>0, "rho <= 69000")
    require(40000*1700 + 3*69000 < 1000*69000, "insufficient contact allowance")
    require(isinstance(weights,list) and len(weights)==3, "expected A,B,C")
    shapes = reference_shapes()
    require(len(shapes)==18, "expected eighteen orientations")
    records = []
    for j,(figure,multipliers) in enumerate(zip(cartesian_figures(),weights)):
        points = link(figure,shapes[6*j:6*j+6])
        require(len(points)==(16,17,17)[j], "wrong core size")
        rows,ncontacts,targets = local_system(points)
        require(isinstance(multipliers,list) and len(multipliers)==len(targets), "direction count")
        largest = 0
        for direction,(target,weights_for_target) in enumerate(zip(targets,multipliers)):
            require(isinstance(weights_for_target,list) and len(weights_for_target)==len(rows)
                    and all(type(w) is int and w>=0 for w in weights_for_target), "invalid multiplier")
            # q = 10^9 target + sum(w_j row_j). As |d_l|<=D,
            # 10^9 target.d <= (||q||_1 + 1000 sum_contact w_j)D.
            q = [10**9 * x for x in target]
            bound = 0
            for index,(w,row) in enumerate(zip(weights_for_target,rows)):
                if w:
                    for m,coefficient in enumerate(row):
                        q[m] += w*coefficient
                    if index<ncontacts:
                        bound += 1000*w
            bound += sum(map(abs,q))
            require(bound < 10**9, ("failed contraction","ABC"[j],direction,bound))
            largest = max(largest,bound)
        # Both signs of all three coordinates were tested, including -u-v.
        # If D>0 one direction attains D, contradicting strict contraction;
        # D=0 reproduces the reference, which has unit contacts.
        require(ncontacts>0, "missing equality witness")
        records.append(dict(figure="ABC"[j],points=len(points),contacts=ncontacts,
                            walls=len(rows)-ncontacts,directions=len(targets),
                            maximum_numerator=largest,denominator=10**9))
    return records


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("weights.json")
    print(json.dumps(audit(json.loads(path.read_bytes())),indent=2))
