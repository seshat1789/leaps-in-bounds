"""Exhaust abstract simple rank-three Perles extensions and match original catalogue rows."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import lzma
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent


def disjoint_families(lines, start=0, used=frozenset(), chosen=()):
    """Each choice records all old secants that will pass through the added point."""
    yield frozenset(chosen)
    for i in range(start, len(lines)):
        if used.isdisjoint(lines[i]):
            yield from disjoint_families(lines, i+1, used.union(lines[i]), chosen+(i,))


def labelled_triples(core, lines, mask):
    zeros = set(core)
    for i in mask:
        zeros.update((a,b,9) for a,b in combinations(lines[i], 2))
    return frozenset(zeros)


def match_rows(patterns, archive, special):
    compressed = archive.read_bytes()
    assert sha256(compressed).hexdigest() == special['SOURCE_HASH']
    rows = lzma.decompress(compressed).decode('ascii').splitlines()
    signatures = {z: special['signatures'](z) for z in patterns}
    by_signature = defaultdict(list)
    for z, sig in signatures.items():
        by_signature[tuple(sorted(sig))].append(z)
    sizes = {len(z) for z in patterns}
    found = {}
    for i, word in enumerate(rows):
        if word.count('0') not in sizes:
            continue
        target = {t for t, c in zip(special['TRIPLES'], word) if c == '0'}
        sig = special['signatures'](target)
        for z in by_signature.get(tuple(sorted(sig)), []):
            perm = special['isomorphism'](z, target, signatures[z], sig)
            if perm is not None:
                assert {tuple(sorted(perm[v] for v in tri)) for tri in z} == target
                assert z not in found
                found[z] = (i, perm)
    assert len(found) == len(patterns)
    return found


def verify(archive, geometry_file, family_file, special_file):
    geometry = runpy.run_path(str(geometry_file))
    family = runpy.run_path(str(family_file))
    special = runpy.run_path(str(special_file))
    core, point_sets, _ = family['chart'](geometry)
    choices = list(disjoint_families(point_sets))
    patterns = {mask: labelled_triples(core, point_sets, mask) for mask in choices}
    assert len(set(patterns.values())) == len(choices)
    indices = match_rows(patterns.values(), archive, special)
    row = {mask: indices[z][0] for mask,z in patterns.items()}
    lines = geometry['secants']()
    minors = {ids: geometry['det'](*(lines[i] for i in ids))
              for ids in combinations(range(15), 3)}
    zero = geometry['ZERO']
    bad = {p for x in minors.values() if x != zero for p in geometry['prime_divisors'](x.norm())}
    assert bad == {2,5}
    regimes = {}
    witnessed = set()
    for name, test in [('generic', lambda x: x == zero),
                       ('char2', lambda x: x.a % 2 == x.b % 2 == 0),
                       ('char5', lambda x: (x.a + 3*x.b) % 5 == 0)]:
        groups = family['intersections'](lines, minors, test)
        strata = family['strata'](point_sets, groups)
        assert set(strata) <= set(choices)
        regimes[name] = {row[m] for m in strata}
        q = {'generic': 11, 'char2': 4, 'char5': 5}[name]
        witnessed.update(row[m] for m,(a,b,c) in strata.items() if a*q*q+b*q+c > 0)
    achievable = set().union(*regimes.values())
    assert witnessed == achievable
    impossible = set(row.values()) - achievable
    assert len(choices) == 71 and len(achievable) == 21
    assert impossible == {3673, 3679, 6796}
    print('labelled choices by number of old secants:',
          dict(sorted(Counter(map(len, choices)).items())))
    print('abstract catalogue rows:', len(set(row.values())), sorted(set(row.values())))
    print('field-realizable:', len(achievable), sorted(achievable))
    print('impossible over every field:', len(impossible), sorted(impossible))
    for i in sorted(impossible):
        masks = [m for m in choices if row[m] == i]
        representative = min(masks, key=lambda m: tuple(sorted(m)))
        print(i, 'representative secants', [point_sets[j] for j in sorted(representative)],
              'chart-to-source labels', indices[patterns[representative]][1])
    return sorted(impossible)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue', type=Path)
    p.add_argument('--geometry', type=Path,
                   default=HERE.parents[1] / 'free-perles' / 'finite-count' / 'replay.py')
    p.add_argument('--family', type=Path, default=HERE.parent / 'replay.py')
    p.add_argument('--special', type=Path, default=HERE.parent / 'exceptional' / 'replay.py')
    args = p.parse_args()
    verify(args.catalogue, args.geometry, args.family, args.special)
