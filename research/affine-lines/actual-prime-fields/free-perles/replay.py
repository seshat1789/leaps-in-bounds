"""Exact certificate for the free Perles extension over prime fields (Python 3)."""
from collections import Counter
import hashlib
from itertools import combinations, product
import lzma
from pathlib import Path
import sys


SOURCE_WORD = "0000************0**********0****0**********0****0****************0*****0******0*****************************************"
SOURCE_SHA256 = "5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49"
CHART_TO_SOURCE = (0, 3, 2, 1, 4, 5, 8, 7, 6, 9)


def points(t):
    return [(1, 0, 0), (0, 1, 0), (1, t, 0), (t, 1, 0),
            (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, t, 1), (t, 1, 1),
            (2, 2, 1)]


def det(u, v, w):
    a, b, c = u
    d, e, f = v
    g, h, i = w
    return a * (e*i - f*h) - b * (d*i - f*g) + c * (d*h - e*g)


def determinant_norm(triple):
    # All third coordinates are constant, so the determinant has degree at most two.
    def value(t):
        cols = points(t)
        return det(*(cols[i] for i in triple))

    c, plus, minus = value(0), value(1), value(-1)
    b = (plus - minus) // 2
    a = plus - b - c
    # Reduce a*t^2 + b*t + c by t^2=t+1, then multiply by the conjugate.
    u, v = c + a, b + a
    return u*u + u*v - v*v


def free_affine_points(p, t):
    pairs = list(combinations(points(t)[:9], 2))
    return [(x, y) for x, y in product(range(p), repeat=2)
            if all(det(u, v, (x, y, 1)) % p for u, v in pairs)]


def verify(catalogue=None):
    triples = list(combinations(range(10), 3))
    nulls = set()
    base, extension = Counter(), Counter()
    for tri in triples:
        n = determinant_norm(tri)
        (extension if 9 in tri else base)[n] += 1
        if n == 0:
            nulls.add(tuple(sorted(CHART_TO_SOURCE[i] for i in tri)))
    assert base == {-1: 36, 0: 12, 1: 36}, base
    assert extension == {-5: 3, -4: 6, -1: 7, 1: 13, 4: 6, 9: 1}, extension
    colex = sorted(triples, key=lambda tri: tri[::-1])
    assert ''.join('0' if tri in nulls else '*' for tri in colex) == SOURCE_WORD
    if catalogue:
        data = Path(catalogue).read_bytes()
        assert hashlib.sha256(data).hexdigest() == SOURCE_SHA256
        assert lzma.decompress(data).decode('ascii').splitlines()[3671] == SOURCE_WORD
        print("Original catalogue file and zero-based row 3671 verified.")
    print("All 120 triple determinants verified; exact source-row match.")
    for p, expected in [(2, {}), (5, {3: 0}), (11, {4: 18, 8: 18})]:
        counts = {t: len(free_affine_points(p, t)) for t in range(p)
                  if (t*t - t - 1) % p == 0}
        assert counts == expected, counts
        print(f"p={p}: free placements by root {counts}")
    print("Permitted primes: 1 or 4 modulo 5.")


if __name__ == '__main__':
    if not __debug__:
        sys.exit("Run without -O so the certificate checks are enabled.")
    verify(*sys.argv[1:])
