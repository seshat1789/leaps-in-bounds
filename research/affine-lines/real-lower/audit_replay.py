"""Independent exact check of four realization models over all secant strata.

Input is the public paired-coordinate stream. Each output row contains a
catalog index and 45 membership counts. The optional stride selects every
catalog index divisible by that number.
"""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import gcd
from pathlib import Path
import random

LABELS = tuple(range(9))
PAIRS = [(i, j) for j in LABELS for i in range(j)]
TRIPLES = [(i, j, k) for k in LABELS for j in range(k) for i in range(j)]
FULL = (1 << len(PAIRS)) - 1


def bracket(a, b, c):
    x, y, z = a
    u, v, w = b
    h, k, l = c
    return x * (v*l - w*k) + y * (w*h - u*l) + z * (u*k - v*h)


def sign(x):
    return int(x > 0) - int(x < 0)


def chirotope(points):
    return [sign(bracket(points[i], points[j], points[k])) for i, j, k in TRIPLES]


def perturb(points, seed):
    rng = random.Random(seed + 85017)
    points = list(points)
    labels = list(LABELS)
    rng.shuffle(labels)
    moves = 0
    for target in labels:
        fixed = [i for i in LABELS if i != target]
        pairs = list(combinations(fixed, 2))
        x = points[target]
        values = [bracket(points[i], points[j], x) for i, j in pairs]
        incidences = [pair for pair, value in zip(pairs, values) if not value]
        if incidences:
            i, j = incidences[0]
            if any(bracket(points[i], points[j], points[k])
                   for pair in incidences for k in pair):
                continue  # Two distinct prescribed lines fix the point.
            directions = [points[i], points[j]]
        else:
            directions = [points[i] for i in fixed]
        rng.shuffle(directions)
        for y in directions:
            if rng.randrange(2):
                y = tuple(-v for v in y)
            slopes = [bracket(points[i], points[j], y) for i, j in pairs]
            if any(not a and b for a, b in zip(values, slopes)):
                continue
            walls = [Fraction(-a, b) for a, b in zip(values, slopes) if a*b < 0]
            if walls:
                step = min(walls) * Fraction(15, 16)
            else:
                step = Fraction(8 * max(map(abs, x)), max(map(abs, y)))
            new = [step.denominator * a + step.numerator * b for a,b in zip(x,y)]
            scale = gcd(*new)
            points[target] = tuple(a // scale for a in new)
            moves += 1
            break
        if moves == 3:
            break
    return points


def strata(points):
    brackets = [[bracket(points[i], points[j], x) for x in points] for i, j in PAIRS]
    lines = {}
    for pair_index, row in enumerate(brackets):
        # Old labels on the geometric secant identify coincident pair lines.
        flat = tuple(i for i, value in enumerate(row) if not value)
        representative, positive, negative = lines.get(flat, (pair_index, 0, 0))
        forward = next(value for value in row if value) > 0
        if forward:
            positive |= 1 << pair_index
        else:
            negative |= 1 << pair_index
        lines[flat] = representative, positive, negative
    original = {sum(1 << k for k,row in enumerate(brackets) if row[i] == 0) for i in LABELS}
    cells = set()
    dimensions = {}
    def record(positive, zero, dimension):
        key = (zero, min(positive, FULL ^ zero ^ positive))
        cells.add(key)
        dimensions[zero] = dimension
    for representative, forward, reverse in lines.values():
        u,v = PAIRS[representative]
        pinned = forward | reverse
        cuts = {}
        positive = 0
        for k, row in enumerate(brackets):
            a, b = row[u], row[v]
            bit = 1 << k
            if b < 0 or (b == 0 and a > 0):
                positive |= bit
            if b:
                cut = Fraction(-a,b)
                cuts[cut] = cuts.get(cut,0) | bit
        def interval():
            record(positive, pinned, 1)
            record(positive | forward, 0, 0)
            record(positive | reverse, 0, 0)
        interval()
        for cut,hits in sorted(cuts.items()):
            zeros = pinned | hits
            if zeros not in original:
                record(positive & ~hits, zeros, 2)
            positive ^= hits
            interval()
    return cells, dimensions


def histogram(index, first, second):
    models = (first, second, perturb(first, index + 1000003), perturb(second, index))
    prescribed = chirotope(first)
    membership = Counter()
    dimensions = {}
    for i, model in enumerate(models):
        if chirotope(model) != prescribed:
            raise ValueError(f"Different signed parent at index {index}")
        cells, kinds = strata(model)
        for zero, kind in kinds.items():
            if dimensions.setdefault(zero, kind) != kind:
                raise ValueError("The stratum dimension changed between models")
        for key in cells:
            membership[key] |= 1 << i
    result = [0] * 45
    for (zero, _),mask in membership.items():
        result[15*dimensions[zero] + mask-1] += 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--stride", type=int, default=1)
    args = parser.parse_args()
    if args.stride < 1:
        raise ValueError("Stride must be positive")
    with args.pairs.open() as source, args.output.open("w", newline="\n") as out:
        for line in source:
            index, *values = map(int,line.split())
            if index % args.stride:
                continue
            if len(values) != 54:
                raise ValueError("Expected 54 coordinate entries")
            points = [tuple(values[k:k+3]) for k in range(0,54,3)]
            print(index, *histogram(index, points[:9], points[9:]), file=out)


if __name__ == "__main__":
    main()
