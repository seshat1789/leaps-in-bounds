"""Exact a posteriori fixed-side rigidity certificate. Run python stress.py."""
import json
from fractions import Fraction as Q
from math import ceil, floor

from frame import EXPECTED, WALLS, Interval, check


def matrix():
    root = Interval(3).sqrt()
    a = (7 + 2 * Interval(11).sqrt()) * root * Q(1, 30)
    b = (14 - Interval(11).sqrt()) * root * Q(1, 30)
    h, H, c = root * Q(1, 2), root*a, 2+a
    u, v = (a+root*b)*Q(1, 2), (root*a-b)*Q(1, 2)
    p = {}
    for level, ids in enumerate(((17,), (15, 6), (4, 8, 11), (18, 19, 7, 13))):
        for j, i in enumerate(ids):
            p[i] = (Interval(j-Q(level, 2)), H+(4-level)*h)
    for i, x in ((14, -2), (16, 0), (21, 2)):
        p[i] = (Interval(x), H)
    p.update({22: (-c, 0), 12: (c, 0), 2: (u-c, v), 1: (c-u, v),
              9: (2*u-c, 0), 10: (c-2*u, 0), 20: (0, H-1)})
    slots = {i: 2*j for j, i in enumerate(sorted(p))}
    rows = {}

    def row(label, entries):
        out = [Interval(0)]*40
        for i, x, y in entries:
            j = slots[i]
            out[j:j+2] = [Interval.lift(x), Interval.lift(y)]
        rows[label] = out

    for i, j in sorted(EXPECTED):
        dx, dy = [x-y for x, y in zip(p[i], p[j])]
        row((i, j), [(i, dx, dy), (j, -dx, -dy)])
    for k, (sites, normal) in enumerate(zip(WALLS, ((0, 1), (h, Q(-1, 2)), (-h, Q(-1, 2))))):
        for i in sorted(sites):
            row(('wall', k, i), [(i, *normal)])
    check(len(rows) == 47 and len(p) == 20, 'frame size')
    return rows


def proposed_inverse(A):
    n = len(A)
    temp = [[float(v) for v in row]+[float(i == j) for j in range(n)]
            for i, row in enumerate(A)]
    for j in range(n):
        k = max(range(j, n), key=lambda i: abs(temp[i][j]))
        temp[j], temp[k] = temp[k], temp[j]
        pivot = temp[j][j]
        check(pivot != 0, 'proposal pivot')
        temp[j] = [v/pivot for v in temp[j]]
        for i in range(n):
            if i != j:
                gain = temp[i][j]
                temp[i] = [x-gain*y for x, y in zip(temp[i], temp[j])]
    scale = 2**40
    return [[Q(round(x*scale), scale) for x in row[n:]] for row in temp]


def verify():
    rows = matrix()
    fixed = {(9,20): Q(1), (18,19): Q(2,100), (7,19): Q(1,100),
             (7,13): Q(2,100), (4,8): Q(1,100), (8,11): Q(1,100),
             (6,15): Q(1,100)}
    basis = [key for key in rows if key not in fixed]
    n = len(basis)
    check(n == 40, 'basis size')
    # One dyadic matrix is used for proposals and for exact residual bounds.
    scale = 2**48
    mid = {k: [Q(round((v.lo+v.hi)*scale/2), scale) for v in r]
           for k, r in rows.items()}
    err = max(max(abs(v.lo-q), abs(v.hi-q)) for k, r in rows.items()
              for v, q in zip(r, mid[k]))
    A = [mid[k] for k in basis]
    W = proposed_inverse(A)
    wn = max(sum(map(abs, r)) for r in W)
    defect = max(sum(abs(int(i == j)-sum(w*a[j] for w, a in zip(r, A) if a[j]))
                     for j in range(n)) for i, r in enumerate(W)) + wn*n*err
    check(defect < 1, 'inverse residual')
    K = ceil(wn/(1-defect))
    rhs = [-sum(f*mid[k][j] for k, f in fixed.items()) for j in range(n)]
    weights = fixed.copy()
    for i, k in enumerate(basis):
        weights[k] = sum(W[j][i]*rhs[j] for j in range(n))
    mass = sum(map(abs, weights.values()))
    residual = max(abs(sum(weights[k]*mid[k][j] for k in rows))
                   for j in range(n)) + err*mass
    correction = n*K*residual
    least = min(weights.values())-correction
    check(least > 0, 'positive exact equilibrium')
    ratio = ceil((mass+n*correction)/least)
    radius = Q(1, 4*K*ratio)
    return dict(rows=len(rows), minor=n, inverse_inf_bound=K,
                min_weight_lower_millionths=floor(10**6*least),
                total_weight_over_min_bound=ratio, radius_open=str(radius))


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
