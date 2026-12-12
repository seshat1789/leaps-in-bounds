"""Verify a frozen t22a local-radius certificate using only Python's stdlib.

Usage: python verify_dual.py weights.json [--max-sweeps 1000]
Input: {"denominator": positive integer, "scale": positive integer,
        "rows": [204 lists of 47 nonnegative integer weights]}.

All geometry is calculated exactly in Q(sqrt(3),sqrt(11)); no LP or
floating coordinates are used. The result concerns labeled frame sites in
fixed base-midpoint Cartesian axes and unit-separation scale. It allows
both loose sites to move. The radius is closed in the coordinate sup norm.
"""

import argparse
import json
from itertools import combinations
from math import isqrt
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


# Vectors of four integer coefficients denote A+B√3+C√11+D√33. All
# coordinates and unit normals below use one common denominator, 60.
Q = 60
ZERO = (0, 0, 0, 0)
ONE = (Q, 0, 0, 0)
SQRT3 = (0, Q, 0, 0)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def times(a, n):
    return tuple(x*n for x in a)


def half(a):
    require(all(x % 2 == 0 for x in a), "nonintegral coordinate numerator")
    return tuple(x//2 for x in a)


def product(a, b):
    # Raw ring product; denominators multiply and are tracked by the caller.
    c = [0]*4
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i ^ j] += x*y*(1, 3, 11, 33)[i & j]
    return tuple(c)


def enclosure(a, bits):
    unit = 1 << bits
    lo = hi = a[0]*unit
    for coeff, radicand in zip(a[1:], (3, 11, 33)):
        r = isqrt(radicand*unit*unit)
        lo += min(coeff*r, coeff*(r+1))
        hi += max(coeff*r, coeff*(r+1))
    return lo, hi, unit


def sign(a):
    if a[1:] == (0, 0, 0):
        return (a[0] > 0) - (a[0] < 0)
    bits = 64
    while True:
        lo, hi, _ = enclosure(a, bits)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
        bits *= 2


def ceil_div(a, b):
    return -((-a)//b)


def ceil_over_Q(a):
    if a[1:] == (0, 0, 0):
        return ceil_div(a[0], Q)
    # A nonrational element in this basis cannot be integral, so endpoints
    # eventually have the same ceiling. Exact rational cancellations above
    # require no precision loop.
    bits = 64
    while True:
        lo, hi, unit = enclosure(a, bits)
        low, high = ceil_div(lo, Q*unit), ceil_div(hi, Q*unit)
        if low == high:
            return high
        bits *= 2


def geometry():
    # Closed-form frame constants a=(7+2√11)/(10√3), b=(14−√11)/(10√3),
    # H=√3*a, k=√3*b, (u,v)=((a+k)/2,(H−b)/2).
    a = (0, 14, 0, 4)
    b = (0, 28, 0, -2)
    H = (42, 0, 12, 0)
    k = (84, 0, -6, 0)
    require(product(SQRT3, a) == times(H, Q) and product(SQRT3, b) == times(k, Q),
            "radical normalization")
    u, v = half(add(a, k)), half(sub(H, b))
    c = add(times(ONE, 2), a)
    p = {22: (times(c, -1), ZERO), 2: (sub(u, c), v), 9: (sub(times(u, 2), c), ZERO),
         20: (ZERO, sub(H, ONE)), 14: (times(ONE, -2), H), 16: (ZERO, H)}
    for i, j in ((22, 12), (2, 1), (9, 10), (14, 21)):
        x, y = p[i]
        p[j] = times(x, -1), y
    for row, labels in enumerate(((18, 19, 7, 13), (4, 8, 11), (15, 6), (17,)), 1):
        for j, site in enumerate(labels):
            p[site] = times(half(ONE), 2*j+row-4), add(H, times(half(SQRT3), row))
    labels = sorted(p)
    require(labels == [i for i in range(1, 23) if i not in (3, 5)], "frame labels")
    columns = {i: 2*j for j, i in enumerate(labels)}
    matrix, pairs = [], []
    for i, j in combinations(labels, 2):
        x, y = (sub(a, b) for a, b in zip(p[i], p[j]))
        gap = sub(add(product(x, x), product(y, y)), times(ONE, Q))
        s = sign(gap)
        require(s >= 0, f"frame overlap at {i,j}")
        if s == 0:
            h, l = columns[i], columns[j]
            matrix.append(((h, x), (h+1, y), (l, times(x, -1)), (l+1, times(y, -1))))
            pairs.append((h, l))
    # Base y>=0, left √3*(x+c)−y>=0, right √3*(c−x)−y>=0.
    # Divide the two sloping wall gradients by 2 to give unit inward normals.
    normals = ((ZERO, ONE), (half(SQRT3), half(times(ONE, -1))),
               (half(times(SQRT3, -1)), half(times(ONE, -1))))
    for wall, normal in enumerate(normals):
        for i in labels:
            x, y = p[i]
            gap = (times(y, Q) if wall == 0 else
                   sub(product(SQRT3, add(c, x) if wall == 1 else sub(c, x)), times(y, Q)))
            s = sign(gap)
            require(s >= 0, f"frame outside wall {wall} at {i}")
            if s == 0:
                matrix.append(((columns[i], normal[0]), (columns[i]+1, normal[1])))
    require(len(pairs) == 31 and len(matrix) == 47, "unexpected contact signature")
    return matrix, pairs


def objectives(pairs):
    # Each objective first uses sign −, then sign +. Differences are
    # displacement of the smaller site label minus that of the larger one.
    return [(i, None) for i in range(40)] + [
        (i+axis, j+axis) for i, j in pairs for axis in (0, 1)]


def certificates(rows, scale, matrix, pairs, targets):
    require(isinstance(rows, list) and len(rows) == 2*len(targets) == 204, "expected 204 rows")
    result = []
    for pos, weights in enumerate(rows):
        require(isinstance(weights, list) and len(weights) == len(matrix)
                and all(type(w) is int and w >= 0 for w in weights),
                f"row {pos}: expected 47 nonnegative integers")
        # Numerators below are Q times scale times the dual defects.
        i, j = targets[pos//2]
        signed = scale if pos%2 else -scale
        res = [ZERO]*40
        res[i] = times(ONE, signed)
        if j is not None:
            res[j] = times(ONE, -signed)
        for w, geom in zip(weights, matrix):
            if w:
                for col, coeff in geom:
                    res[col] = add(res[col], times(coeff, w))
        defect = ZERO
        for elem in res:
            defect = add(defect, times(elem, sign(elem)))
        err = ceil_over_Q(defect)
        require(err >= 0, "negative absolute defect")
        result.append((err, [(k, w) for k, w in enumerate(weights[:len(pairs)]) if w]))
    return result


def verify(data, max_sweeps=1000):
    require(isinstance(data, dict) and set(data) == {"denominator", "scale", "rows"},
            "expected denominator, scale and rows")
    den, grid = data["denominator"], data["scale"]
    require(type(den) is int and den > 0 and type(grid) is int and grid > 0,
            "denominator and scale must be positive integers")
    require(type(max_sweeps) is int and max_sweeps > 0, "invalid sweep limit")
    matrix, pairs = geometry()
    targets = objectives(pairs)
    duals = certificates(data["rows"], grid, matrix, pairs, targets)

    # Suppose 0<D=||d||∞<=1/den, and write v=d/D. For each unit pair,
    # -M_p v <= D*||v_i−v_j||²/2; for active walls -M_w v<=0. The error
    # term (g+M^T w/grid)·v is at most its 1-norm since ||v||∞=1.
    # Entries below are INTEGER interval endpoints for grid*g·v.
    boxes = [(-grid, grid)]*40 + [(-2*grid, 2*grid)]*(len(targets)-40)
    divisor = 2*den*grid*grid
    for sweep in range(1, max_sweeps+1):
        energy = []
        for h, (a, b) in enumerate(pairs):
            squared = 0
            for axis in (0, 1):
                alo, ahi = boxes[a+axis]
                blo, bhi = boxes[b+axis]
                dlo, dhi = boxes[40+2*h+axis]
                lo, hi = max(alo-bhi, dlo), min(ahi-blo, dhi)
                require(lo <= hi, "inconsistent difference bounds")
                squared += max(lo*lo, hi*hi)
            energy.append(squared)
        new = []
        for h, (lo, hi) in enumerate(boxes):
            sides = []
            for index in (2*h, 2*h+1):
                err, weights = duals[index]
                numerator = sum(w*energy[pair] for pair, w in weights)
                sides.append(err + ceil_div(numerator, divisor))
            new.append((max(lo, -sides[0]), min(hi, sides[1])))
        largest = max(max(-lo, hi) for lo, hi in new[:40])
        if largest < grid:
            return {"closed_radius": f"1/{den}", "signed_directions": len(duals),
                    "sweeps": sweep, "final_max_numerator": largest, "scale": grid}
        require(new != boxes, f"no contraction at sweep {sweep}")
        boxes = new
    raise ValueError(f"no strict coordinate contraction within {max_sweeps} sweeps")


def unique_keys(items):
    result = {}
    for key, value in items:
        require(key not in result, f"duplicate JSON key {key}")
        result[key] = value
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--max-sweeps", type=int, default=1000)
    args = parser.parse_args()
    with args.certificate.open("r", encoding="utf-8") as stream:
        payload = json.load(stream, object_pairs_hook=unique_keys)
    print(json.dumps(verify(payload, args.max_sweeps), indent=2))
