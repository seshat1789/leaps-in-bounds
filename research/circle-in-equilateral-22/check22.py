"""Independent exact replay for four-integer hunt22 propagation records.

replay(mask, operations) requires a terminal pair contradiction.
replay(mask, operations, require_terminal=False) also accepts an unfinished
trace and returns the exact surviving boxes. stall_report(result) is an
optional exhaustive check for remaining integer one-step moves. A surviving
box system does not establish a packing. The geometric premise fixes the
three corner points at the triangle vertices; occupying their grid cells
alone does not imply this premise. Other occupied labels have one point each.

CLI: python check22.py MASK TRACE.json [--allow-open] [--check-stall]
MASK is decimal or 0x-prefixed. TRACE.json is an array of [i,j,k,t] rows.
Uses only Python's standard library and does not call hunt22 or an LP solver.
"""

import argparse
import json
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import isqrt
from pathlib import Path


R = 65536
S = 6*R
N = 36
CORNERS = (0, 5, 20)
CORNER_MASK = sum(1 << i for i in CORNERS)


def threshold():
    """Prove V < (S/L)^2 < V+1 for L=4+(7+2*sqrt(11))/(5*sqrt(3))."""
    den = 1 << 64

    def radical(n):
        a = isqrt(n*den*den)
        if not a*a < n*den*den < (a+1)*(a+1):
            raise ArithmeticError("radical enclosure must be strict")
        return Fraction(a, den), Fraction(a+1, den)

    a, b = radical(3)
    c, d = radical(11)
    low_L = 4+(7+2*c)/(5*b)
    high_L = 4+(7+2*d)/(5*a)
    low = (S/high_L)**2
    high = (S/low_L)**2
    floor = low.numerator//low.denominator
    if not floor < low < high < floor+1:
        raise ArithmeticError("radical bracket does not certify a unique strict floor")
    return floor


V = threshold()


def initial_boxes(mask):
    if type(mask) is not int or not 0 <= mask < 1 << N or mask & CORNER_MASK != CORNER_MASK:
        raise ValueError("mask must use 36 or fewer bits and include corners 0, 5, 20")
    # Lexicographic order within the upright and then the inverted triangles.
    labels = [(a, b, level-a-b) for level in (5, 4)
              for a in range(level+1) for b in range(level+1-a)]
    boxes = {}
    for i, label in enumerate(labels):
        if not (mask >> i) & 1:
            continue
        if i in CORNERS:
            vertex = tuple(S if a == 5 else 0 for a in label)
            boxes[i] = vertex+vertex
        else:
            boxes[i] = tuple(R*a for a in label)+tuple(R*(a+1) for a in label)
    return boxes


@lru_cache(maxsize=16384)
def vertices(box):
    """All vertices of {lo<=p<=hi, sum(p)=S}, including segments/points.

    Each extreme point fixes two distinct coordinates at box endpoints:
    otherwise two free components can vary oppositely in a neighborhood.
    Every enumerated point is checked against every coordinate interval.
    The listed vertices are integral, but the represented points are real.
    """
    points = set()
    for i, j in combinations(range(3), 2):
        k = 3-i-j
        for a, b in product((box[i], box[i+3]), (box[j], box[j+3])):
            point = [0, 0, 0]
            point[i], point[j], point[k] = a, b, S-a-b
            if all(box[m] <= point[m] <= box[m+3] for m in range(3)):
                points.add(tuple(point))
    return tuple(sorted(points))


def cut(box, face, t):
    """Intersect one halfspace, then project its vertices onto each axis."""
    clipped = list(box)
    clipped[face] = t
    points = vertices(tuple(clipped))
    if not points:
        raise ArithmeticError("unexpected empty slice at a cut inside the projected interval")
    axes = tuple(zip(*points))
    return tuple(map(min, axes))+tuple(map(max, axes))


def witness(a, b):
    """Return a vertex pair violating the close bound, or None if all pass.

    The product of the two section polygons is the convex hull of all
    pairs of vertices. The squared Euclidean norm of their difference
    is convex. Hence these checks bound EVERY pair in the real polygons.
    Using both actual sections can be stronger than hunt22's relaxed
    intersection of the coordinatewise difference box with the zero plane.
    """
    for p in vertices(a):
        for q in vertices(b):
            x, y = p[0]-q[0], p[1]-q[1]
            # Since the differences sum to zero this is half their squared
            # three-coordinate norm, i.e. the squared Euclidean distance.
            dist = x*x+x*y+y*y
            if dist > V:
                return p, q, dist
    return None


@dataclass
class Result:
    contradiction: bool
    operations: int
    boxes: dict
    core: int | None


def replay(mask, operations, *, require_terminal=True):
    """Check all records. The returned core is a sufficient dependency mask."""
    boxes = initial_boxes(mask)
    deps = {i: 1 << i for i in boxes}
    core = None
    count = 0
    for count, op in enumerate(operations, 1):
        if core is not None:
            raise ValueError(f"record {count}: data after terminal contradiction")
        if not isinstance(op, (tuple, list)) or len(op) != 4 or any(type(n) is not int for n in op):
            raise ValueError(f"record {count}: expected four integer fields")
        i, j, k, t = op
        if i == j or i not in boxes or j not in boxes:
            raise ValueError(f"record {count}: expected two different occupied labels")
        if k == 6:
            if t != 0:
                raise ValueError(f"record {count}: terminal threshold must be zero")
            failure = witness(boxes[i], boxes[j])
            if failure is not None:
                raise ValueError(f"record {count}: terminal fails at {failure}")
            core = CORNER_MASK | deps[i] | deps[j]
            continue
        if not 0 <= k < 6:
            raise ValueError(f"record {count}: unknown face {k}")
        if i in CORNERS:
            raise ValueError(f"record {count}: fixed corner cannot be trimmed")
        b = boxes[i]
        axis = k % 3
        if not b[axis] <= t <= b[axis+3] or t == b[k]:
            raise ValueError(f"record {count}: cut must progress within current interval")
        rejected = cut(b, (k+3) % 6, t)
        failure = witness(rejected, boxes[j])
        if failure is not None:
            raise ValueError(f"record {count}: discarded half not proved close at {failure}")
        # Both halves contain the cut plane. Exclusion of the entire opposite
        # closed half suffices for retaining the designated closed half.
        boxes[i] = cut(b, k, t)
        deps[i] |= deps[j]
    if require_terminal and core is None:
        raise ValueError("open trace: no terminal contradiction")
    return Result(core is not None, count, boxes, core)


def stall_report(result):
    """Return the first remaining pair or integer one-step trim, if any.

    For a face, every larger same-direction discard contains the unit-width
    discard. A witness beyond V in that smallest slice rules out all larger
    trims justified by the same partner. Thus absence of a move is a fixed
    point only for these single-partner, integer-grid rules on these boxes.
    Multi-point constraints, finer cuts and branching can still exclude them.
    """
    if result.contradiction:
        raise ValueError("stall check requires an open trace")
    boxes = result.boxes
    for i, j in combinations(boxes, 2):
        if witness(boxes[i], boxes[j]) is None:
            return (i, j, 6, 0)
    for i, b in boxes.items():
        if i in CORNERS:
            continue
        for k in range(6):
            axis = k % 3
            if b[axis] == b[axis+3]:
                continue
            t = b[k]+(1 if k < 3 else -1)
            rejected = cut(b, (k+3) % 6, t)
            for j, other in boxes.items():
                if j != i and witness(rejected, other) is None:
                    return (i, j, k, t)
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mask", type=lambda n: int(n, 0))
    ap.add_argument("trace", type=Path)
    ap.add_argument("--allow-open", action="store_true")
    ap.add_argument("--check-stall", action="store_true")
    args = ap.parse_args()
    with args.trace.open(encoding="utf-8") as stream:
        result = replay(args.mask, json.load(stream), require_terminal=not args.allow_open)
    report = {"threshold": V, "operations": result.operations, "contradiction": result.contradiction,
              "core": result.core}
    if not result.contradiction:
        report["boxes"] = result.boxes
        if args.check_stall:
            move = stall_report(result)
            report["available_move"] = move
            report["integer_single_partner_fixed_point"] = move is None
    print(json.dumps(report, sort_keys=True))
