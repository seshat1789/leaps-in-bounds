"""Count literal unlabelled ten-point subsets of PG(2,q) with a Perles deletion."""
import argparse
from fractions import Fraction
import hashlib
import lzma
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
TYPES = (3671, 3672, 3674, 3675, 3676, 3677, 3678, 3680, 4412, 4532, 4565,
         4596, 4599, 4600, 4724, 4799, 4821, 4939, 4942, 6787, 6797)


def multiplicities(archive, special):
    compressed = archive.read_bytes()
    assert hashlib.sha256(compressed).hexdigest() == special['SOURCE_HASH']
    rows = lzma.decompress(compressed).decode('ascii').splitlines()
    def triples(i):
        return {tri for tri, flag in zip(special['TRIPLES'], rows[i]) if flag == '0'}
    # Row 3671 consists of the Perles base plus a unique point on no triple.
    reference = triples(3671)
    signature = special['signatures'](reference)
    result = {}
    for i in TYPES:
        original = triples(i)
        count = 0
        for deleted in range(10):
            # Keeping the label as an isolated vertex turns this into a ten-label test.
            left = {tri for tri in original if deleted not in tri}
            if len(left) != len(reference):
                continue
            actual = special['signatures'](left)
            if sorted(actual) != sorted(signature):
                continue
            if special['isomorphism'](reference, left, signature, actual) is not None:
                count += 1
        assert count >= 1
        result[i] = count
    return result


def group_order(q):
    return (q**3-1)*(q**3-q)*(q**3-q*q)//(q-1)


def total(q, p, polynomials, extra, divisors):
    h = 4 if p == 5 else 2
    bases = group_order(q)//h
    counts = dict(extra.get(p, {}))
    for i, regimes in polynomials.items():
        a, b, c = regimes[{2: 1, 5: 2}.get(p, 0)]
        counts[i] = a*q*q + b*q + c
    assert sum(counts.values()) == q*q+q-8
    subsets = {i: Fraction(bases*n, divisors[i]) for i, n in counts.items()}
    assert all(n.denominator == 1 for n in subsets.values())
    return sum(subsets.values())


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so all checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('--family', type=Path, default=HERE.parent / 'replay.py')
    parser.add_argument('--special', type=Path, default=HERE.parent / 'exceptional' / 'replay.py')
    parser.add_argument('--geometry', type=Path,
                        default=HERE.parents[1] / 'free-perles' / 'finite-count' / 'replay.py')
    args = parser.parse_args()
    special = runpy.run_path(str(args.special))
    family = runpy.run_path(str(args.family))
    divisors = multiplicities(args.catalogue, special)
    print('multiple Perles deletions:', {i:d for i,d in divisors.items() if d > 1})
    assert {i:d for i,d in divisors.items() if d > 1} == {3680:6, 4600:2, 4942:2, 6797:5}
    polynomials = family['verify'](args.geometry, args.catalogue)
    extra = special['verify'](args.catalogue, args.geometry, args.family)
    for q,p in [(4,2), (5,5), (9,3), (11,11), (16,2), (19,19), (25,5)]:
        n = total(q, p, polynomials, extra, divisors)
        h = 4 if p == 5 else 2
        correction = Fraction(409,30) if p == 2 else Fraction(44,5)
        assert n == group_order(q)//h * (q*q + q - correction)
        print('q', q, 'distinct ten-point sets', n)
