"""Identify exceptional Perles extensions against the original matroid catalogue."""
import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import combinations
import lzma
import json
import subprocess
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
TRIPLES = sorted(combinations(range(10), 3), key=lambda tri: tri[::-1])
SOURCE_HASH = '5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49'


def signatures(zeros):
    """Vertex invariants used only to prune the exact isomorphism search."""
    degree = Counter(j for tri in zeros for j in tri)
    pair_degree = Counter(pair for tri in zeros for pair in combinations(tri, 2))
    def signature(i):
        neighbors = tuple(sorted((degree[j], pair_degree[tuple(sorted((i, j)))])
                                 for j in range(10) if j != i))
        return degree[i], neighbors
    return tuple(signature(i) for i in range(10))


def isomorphism(left, right, first, second):
    candidates = [[j for j in range(10) if second[j] == first[i]] for i in range(10)]
    order = sorted(range(10), key=lambda i: len(candidates[i]))
    assigned = {}
    def extend():
        if len(assigned) == 10:
            return tuple(assigned[i] for i in range(10))
        x = order[len(assigned)]
        for y in candidates[x]:
            if y in assigned.values():
                continue
            if any((tuple(sorted((i, j, x))) in left) !=
                   (tuple(sorted((assigned[i], assigned[j], y))) in right)
                   for i, j in combinations(assigned, 2)):
                continue
            assigned[x] = y
            answer = extend()
            if answer is not None:
                return answer
            del assigned[x]
        return None
    return extend()


def exceptional_types(geometry, family):
    core, point_sets, _ = family['chart'](geometry)
    lines = geometry['secants']()
    minors = {ids: geometry['det'](*(lines[i] for i in ids))
              for ids in combinations(range(15), 3)}
    zero = geometry['ZERO']
    bad = {p for b in minors.values() if b != zero for p in geometry['prime_divisors'](b.norm())}
    assert bad == {2, 5}
    def strata(test):
        groups = family['intersections'](lines, minors, test)
        return family['strata'](point_sets, groups)
    generic = strata(lambda b: b == zero)
    result = {}
    for p, test in [(2, lambda b: b.a % 2 == b.b % 2 == 0),
                    (5, lambda b: (b.a + 3*b.b) % 5 == 0)]:
        exceptional = strata(test)
        extras = {m for m in exceptional if m not in generic}
        assert all(exceptional[m] == (0, 0, 1) for m in extras)
        assert len(extras) == {2: 9, 5: 6}[p]
        labelled = []
        for mask in extras:
            zeros = set(core)
            for i in mask:
                zeros.update((a, b, 9) for a, b in combinations(point_sets[i], 2))
            labelled.append(frozenset(zeros))
        result[p] = labelled
    return result


def verify(catalogue, geometry_path, family_path, direct=False):
    geometry = runpy.run_path(str(geometry_path))
    family = runpy.run_path(str(family_path))
    by_p = exceptional_types(geometry, family)
    compressed = catalogue.read_bytes()
    assert hashlib.sha256(compressed).hexdigest() == SOURCE_HASH
    rows = lzma.decompress(compressed).decode('ascii').splitlines()
    labels = set().union(*by_p.values())
    sig = {z: signatures(z) for z in labels}
    indices = defaultdict(list)
    for z, vertex_signatures in sig.items():
        indices[tuple(sorted(vertex_signatures))].append(z)
    sizes = {len(z) for z in labels}
    matches = defaultdict(list)
    for i, word in enumerate(rows):
        if word.count('0') not in sizes:
            continue
        zeros = frozenset(t for t, value in zip(TRIPLES, word) if value == '0')
        actual = signatures(zeros)
        for z in indices.get(tuple(sorted(actual)), []):
            perm = isomorphism(z, zeros, sig[z], actual)
            if perm is not None:
                assert {tuple(sorted(perm[v] for v in t)) for t in z} == zeros
                matches[z].append(i)
    assert all(len(matches[z]) == 1 for z in labels)
    counts = {}
    for p, items in by_p.items():
        counts[p] = dict(sorted(Counter(matches[z][0] for z in items).items()))
        print('characteristic', p, 'catalogue row: placements', counts[p])
    assert len(set(counts[2]) & set(counts[5])) == 0
    assert counts == {2: {3680: 1, 4600: 4, 4942: 4}, 5: {3677: 2, 4821: 4}}
    if direct:
        ordinary = json.loads((family_path.parent / 'rows.json').read_text())
        extra = sorted(set(counts[2]) | set(counts[5]))
        selection = ordinary + [(i, rows[i]) for i in extra]
        cmd = ['node', str(family_path.parent / 'enumerate.cjs'), '-']
        out = subprocess.check_output(cmd, input=json.dumps(selection), text=True)
        for size, tally in json.loads(out).items():
            q = int(size)
            expected = counts[2] if q in (4, 16) else counts[5] if q in (5, 25) else {}
            assert {i: tally[str(i)] for i in extra if str(i) in tally} == expected
            assert 'other' not in tally and sum(tally.values()) == q*q + q - 8
        print('All remaining positions directly matched at q = 4, 5, 9, 11, 16, 19, 25.')
    return counts


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so all checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('--family', type=Path, default=HERE.parent / 'replay.py')
    parser.add_argument('--geometry', type=Path,
                        default=HERE.parents[1] / 'free-perles' / 'finite-count' / 'replay.py')
    parser.add_argument('--direct', action='store_true', help='Check all 21 rows by finite-plane enumeration')
    args = parser.parse_args()
    verify(args.catalogue, args.geometry, args.family, args.direct)
