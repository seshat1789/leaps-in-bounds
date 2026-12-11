"""Verify a dyadic box-tree certificate using integer arithmetic only.

The polar inequalities are (P + sqrt(2) Q).x <= 3. P,Q are the
coefficients of the source unit centers scaled by 6. The root covers
every orbit under the directly checked isometries below.
"""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "independent"))
import reconstruct


def build_system(numerator, denominator):
    rows = set(reconstruct.pts(reconstruct.select()[0]))
    zero = (0,) * 11
    assert len(rows) == 604
    assert 0 < numerator**2 < 2 * denominator**2 and denominator > 0
    for k in range(9):
        signs = tuple(-1 if min(i, 8) == k else 1 for i in range(11))
        def signed(v):
            return tuple(s * t for s, t in zip(signs, v))
        assert all((signed(p), signed(q)) in rows for p, q in rows)
    symmetries = json.loads((here.parent / "independent/orbit.json").read_bytes())
    images = set()
    for perm in symmetries["head_permutation_stabilizer"]:
        assert sorted(perm) == list(range(8))
        move = perm + [8, 9, 10]
        assert all((tuple(p[j] for j in move), tuple(q[j] for j in move)) in rows for p, q in rows)
        images.add(perm[0])
    assert images == set(range(8))
    for k in range(8):
        assert (tuple(6 if i == k else 0 for i in range(11)), zero) in rows
    frame = reconstruct.frame
    for u, v in combinations(frame, 2):
        assert sum(a * b for a, b in zip(u, v)) == 0
        assert sum(a * a for a in u) == sum(b * b for b in v) == 9
        for i, j in product((-1, 1), repeat=2):
            assert (zero, (0,) * 8 + tuple(i * a + j * b for a, b in zip(u, v))) in rows
    # In the orthonormal frame U/3, each pair of tail coordinates has
    # |z_i|+|z_j| <= 1/sqrt(2). Summing their squared inequalities gives
    # 2 ||z||^2 <= 3/2. Thus each tail coordinate is inside [-1,1].
    matrix = set()
    for p, q in rows:
        if min(p[:8]) < 0:
            continue
        assert not any(q[:8])
        if any(q):
            assert not any(p[8:]) and (p, tuple(-t for t in q)) in rows
        matrix.add(tuple(denominator * a + numerator * b for a, b in zip(p, q)))
    matrix = sorted(matrix)
    bounds = [3 * denominator] * len(matrix)
    for k in range(1, 8):
        matrix.append(tuple((i == k) - (i == 0) for i in range(11)))
        bounds.append(0)
    return rows, matrix, bounds


def corner_triples(rows):
    zero = (0,) * 11
    blocks = {tuple(i for i, v in enumerate(p) if v) for p, q in rows
              if q == zero and max(map(abs, p)) == 3}
    for block in blocks:
        assert len(block) == 4
        for signs in product((-3, 3), repeat=4):
            members = dict(zip(block, signs))
            assert (tuple(members.get(i, 0) for i in range(11)), zero) in rows
    triples = [t for t in combinations(range(8), 3)
               if all(sum(p[i] for i in t) <= 6 for p, q in rows)]
    assert len(triples) == 8
    for t in triples:
        outside = [i for i in range(11) if i not in t]
        choices = [[tuple(i for i in t if i in b) for b in blocks
                    if j in b and len(set(t).intersection(b)) == 2] for j in outside]
        assert all(choices)
        # On each ordered simplex of relative coordinate deficits, the
        # smallest sum of two deficits has a fixed minimizing pair. The
        # sum of its squares and the three deficit squares is convex.
        for order in permutations(t):
            for k in (1, 2, 3):
                tops = order[:k]
                score = k + sum(min(sum(i in tops for i in pair) for pair in options)**2
                                for options in choices)
                assert 9 * score <= 35 * k * k
    return triples


def verify(path):
    with gzip.open(path, "rt") as stream:
        cert = json.load(stream)
    den, target = cert["den"], cert["threshold"]
    assert isinstance(den, int) and den >= 2 and den & (den - 1) == 0
    assert isinstance(target, int) and 0 < target <= 1000
    rows, matrix, b = build_system(*cert.get("radical", [7, 5]))
    corners = corner_triples(rows)
    boxes = [([0]*9 + [-den]*2, [den//2]*8 + [den]*3)]
    counts = Counter()
    largest = None
    for node in cert["tree"]:
        lo, hi = boxes.pop()
        if type(node) is int:
            if node < 0:
                assert target == 750 and 0 <= -1-node < len(corners)
                assert 70 * sum(lo[i] for i in corners[-1-node]) > 87 * den
                counts["corner"] += 1
                continue
            assert 0 <= node < 11
            midpoint = (lo[node] + hi[node]) // 2
            assert lo[node] < midpoint < hi[node]
            upper, lower = hi.copy(), lo.copy()
            upper[node] = lower[node] = midpoint
            boxes.extend([(lower, hi), (lo, upper)])
            counts["split"] += 1
            continue
        assert isinstance(node, list)
        residual = [l + u for l, u in zip(lo, hi)]
        score = -sum(l * u for l, u in zip(lo, hi))
        indices = set()
        for i, weight in node:
            assert type(i) is int and 0 <= i < len(b) and i not in indices
            assert type(weight) is int and weight > 0
            indices.add(i)
            score += den * weight * b[i]
            for j, a in enumerate(matrix[i]):
                residual[j] -= weight * a
        score += sum(max(c * l, c * u) for c, l, u in zip(residual, lo, hi))
        assert score * 1000 < den * den * target
        largest = score if largest is None else max(largest, score)
        counts["strict"] += 1
    assert not boxes
    assert counts["strict"] + counts["corner"] == counts["split"] + 1
    return dict(counts=counts, largest_strict_bound=str(Fraction(largest, den**2)),
                corner_supports=corners)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    print(json.dumps(verify(parser.parse_args().certificate)))
