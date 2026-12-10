"""Placement polynomials for the 16 real Perles extension types, standard Python 3."""
import argparse
from collections import Counter
import hashlib
from itertools import combinations, permutations, product
import json
import lzma
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ALL_TRIPLES = sorted(combinations(range(10), 3), key=lambda tri: tri[::-1])
SOURCE_HASH = "5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49"


def chart(geometry):
    points, det, zero = geometry['POINTS'], geometry['det'], geometry['ZERO']
    pairs = list(combinations(range(9), 2))
    cores = {tri for tri in combinations(range(9), 3)
             if det(*(points[i] for i in tri)) == zero}
    representatives = {}
    for i, j in pairs:
        incident = tuple(k for k in range(9)
                         if det(points[i], points[j], points[k]) == zero)
        representatives.setdefault(incident, (i, j))
    return cores, list(representatives), list(representatives.values())


def masks_for_row(word, core, representative_pairs):
    """Enumerate all identifications of a nine-point deletion with our labelled core."""
    zeros = {tri for tri, flag in zip(ALL_TRIPLES, word) if flag == '0'}
    deg = Counter(i for tri in core for i in tri)
    groups = {k: [i for i in range(9) if deg[i] == k] for k in sorted(set(deg.values()))}
    masks = set()
    for tenth in range(10):
        remaining = [i for i in range(10) if i != tenth]
        sub = {tri for tri in zeros if tenth not in tri}
        degrees = Counter(i for tri in sub for i in tri)
        if sorted(degrees[i] for i in remaining) != sorted(deg.values()):
            continue
        targets = [[j for j in remaining if degrees[j] == k] for k in groups]
        source = [i for group in groups.values() for i in group]
        for perm in product(*(permutations(group) for group in targets)):
            image = dict(zip(source, (j for block in perm for j in block)))
            if any(tuple(sorted(image[i] for i in tri)) not in sub for tri in core):
                continue
            mask = frozenset(h for h, (a, b) in enumerate(representative_pairs)
                             if tuple(sorted((image[a], image[b], tenth))) in zeros)
            masks.add(mask)
    assert masks
    return masks


def intersections(lines, minors, vanishes):
    groups = set()
    for i, j in combinations(range(len(lines)), 2):
        through = {i, j}
        for k in range(len(lines)):
            if k not in (i, j) and vanishes(minors[tuple(sorted((i, j, k)))]):
                through.add(k)
        groups.add(frozenset(through))
    return groups


def strata(lines, groups):
    """Count distinct non-base points per exact secant mask as a polynomial in q."""
    # The coefficient tuple is in descending powers: q^2, q, constant.
    base = {frozenset(h for h, line in enumerate(lines) if i in line) for i in range(9)}
    assert len(base) == 9 and base <= groups
    counts = {mask: (0, 0, 1) for mask in groups - base}
    for i in range(len(lines)):
        on_line = sum(i in group for group in groups)
        counts[frozenset([i])] = (0, 1, 1 - on_line)
    correction = sum(len(group) - 1 for group in groups)
    counts[frozenset()] = (1, -14, correction - 14)
    assert tuple(map(sum, zip(*counts.values()))) == (1, 1, -8)
    return counts


def verify(geometry_path, archive=None):
    rows = json.loads((HERE / 'rows.json').read_text())
    assert len({index for index, _ in rows}) == len(rows) == 16
    if archive:
        compressed = archive.read_bytes()
        assert hashlib.sha256(compressed).hexdigest() == SOURCE_HASH
        source = lzma.decompress(compressed).decode('ascii').splitlines()
        assert all(source[i] == w for i, w in rows)
    geometry = runpy.run_path(str(geometry_path))
    core, point_sets, pairs = chart(geometry)
    lines = geometry['secants']()
    assert len(lines) == len(point_sets) == 15
    for line, inds in zip(lines, point_sets):
        assert tuple(i for i, pt in enumerate(geometry['POINTS'])
                     if sum((a*b for a, b in zip(line, pt)), geometry['ZERO'])
                     == geometry['ZERO']) == inds
    rows_to_masks = {i: masks_for_row(word, core, pairs) for i, word in rows}
    assert len(set.union(*rows_to_masks.values())) == sum(map(len, rows_to_masks.values()))
    minors = {ids: geometry['det'](*(lines[i] for i in ids))
              for ids in combinations(range(15), 3)}
    bad = {p for b in minors.values() if b != geometry['ZERO']
           for p in geometry['prime_divisors'](b.norm())}
    assert bad == {2, 5}
    zero_tests = [lambda b: b == geometry['ZERO'],
                  lambda b: b.a % 2 == b.b % 2 == 0,
                  lambda b: (b.a + 3*b.b) % 5 == 0]
    regimes = [strata(point_sets, intersections(lines, minors, test)) for test in zero_tests]
    assert set(regimes[0]) == set.union(*rows_to_masks.values())
    polynomials = {}
    for i, masks in rows_to_masks.items():
        by_regime = []
        for counts in regimes:
            by_regime.append(tuple(map(sum, zip(*(counts.get(m, (0, 0, 0)) for m in masks)))))
        polynomials[i] = by_regime
        print(i, *by_regime)
    return polynomials


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O so all checks are enabled.")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--geometry', type=Path,
                      default=HERE.parent / 'free-perles' / 'finite-count' / 'replay.py')
    args.add_argument('--catalogue', type=Path)
    args.add_argument('--direct', action='store_true', help='Compare with independent Node.js enumeration')
    opt = args.parse_args()
    polynomials = verify(opt.geometry, opt.catalogue)
    if opt.direct:
        out = subprocess.check_output(['node', str(HERE / 'enumerate.cjs')], text=True)
        for size, direct in json.loads(out).items():
            q = int(size)
            regime = 1 if q in (4, 16) else 2 if q in (5, 25) else 0
            tally = {}
            for row, polys in polynomials.items():
                a, b, c = polys[regime]
                n = a*q*q + b*q + c
                if n:
                    tally[str(row)] = n
            other = q*q + q - 8 - sum(tally.values())
            if other:
                tally['other'] = other
            assert direct == tally, (q, direct, tally)
        print("Independent enumeration matched every count at q = 4, 5, 9, 11, 16, 19, 25.")
