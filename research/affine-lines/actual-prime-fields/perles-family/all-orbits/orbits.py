"""Exact unmarked projective orbit counts for all 21 ten-point Perles extension types."""
import argparse
from collections import defaultdict
from functools import reduce
from hashlib import sha256
from itertools import combinations
import json
import lzma
from math import gcd
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ROWS = (3671,3672,3674,3675,3676,3677,3678,3680,4412,4532,4565,
        4596,4599,4600,4724,4799,4821,4939,4942,6787,6797)
MULTIPLE = {3680,4600,4942,6797}


def add(table, row, poly, weight=1):
    for i, coefficient in enumerate(poly):
        table[row][i] += weight*coefficient


def verify(archive, geometry_file, family_file):
    geom, family = (runpy.run_path(str(f)) for f in (geometry_file, family_file))
    data = archive.read_bytes()
    assert sha256(data).hexdigest() == family['SOURCE_HASH']
    words = lzma.decompress(data).decode('ascii').splitlines()
    core, point_sets, pairs = family['chart'](geom)
    row = {}
    for i in ROWS:
        for mask in family['masks_for_row'](words[i], core, pairs):
            assert mask not in row
            row[mask] = i
    lines = geom['secants']()
    zero = geom['ZERO']
    cuts = [(zero-c, a+b) for a,b,c in lines]
    minors = {ids: geom['det'](*(lines[i] for i in ids)) for ids in combinations(range(15),3)}
    def wedge(x,y):
        return x[0]*y[1] - x[1]*y[0]
    tests = list(minors.values()) + [wedge(x,y) for x,y in combinations(cuts,2)]
    # Include tests for the two directions at infinity and coordinates of the diagonal cuts.
    tests.extend(v for a,b,c in lines for v in (a+b,a-b,c))
    bad = {p for x in tests if x != zero for p in geom['prime_divisors'](x.norm())}
    assert bad == {2,5}
    base = {frozenset(h for h,ids in enumerate(point_sets) if i in ids) for i in range(9)}
    output = {i: {} for i in ROWS}
    for regime, order, vanishes in [
        ('generic',2,lambda x: x == zero),
        ('char2',2,lambda x: x.a%2 == x.b%2 == 0),
        ('char5',4,lambda x: (x.a+3*x.b)%5 == 0)
    ]:
        groups = family['intersections'](lines, minors, vanishes)
        placements = family['strata'](point_sets, groups)
        numerator = defaultdict(lambda: [0,0,0])
        for mask, poly in placements.items():
            add(numerator,row[mask],poly)

        # The swap fixes the diagonal and, in odd characteristic, the opposite direction at infinity.
        assert all(not all(vanishes(x) for x in cut) for cut in cuts)
        diagonal = {frozenset(i for i,y in enumerate(cuts) if vanishes(wedge(x,y))) for x in cuts}
        add(numerator,row[frozenset()],(0,1,1-len(diagonal)))
        for mask in diagonal-base:
            add(numerator,row[mask],(0,0,1))
        plus = frozenset(i for i,(a,b,c) in enumerate(lines) if vanishes(a+b))
        minus = frozenset(i for i,(a,b,c) in enumerate(lines) if vanishes(a-b))
        assert plus not in base and minus not in base
        if regime != 'char2':
            add(numerator,row[minus],(0,0,1))

        if regime == 'char5':
            # Each quarter-turn fixes only the origin affinely and the two eigen-directions at infinity.
            for mask in (plus,minus):
                add(numerator,row[mask],(0,0,1),2)

        for i in ROWS:
            if i in MULTIPLE:
                # The earlier unmarked classifications prove one orbit wherever these rows occur.
                present = int(any(row[mask] == i for mask in placements))
                output[i][regime] = [0,0,present,1]
            else:
                coeff = list(numerator[i]) + [order]
                divisor = reduce(gcd, coeff)
                output[i][regime] = [n//divisor for n in coeff]
    return output


def evaluate(coeff,q):
    a,b,c,h = coeff
    n,r = divmod(a*q*q+b*q+c,h)
    assert r == 0 and n >= 0
    return n


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('--geometry',type=Path,default=HERE.parents[1]/'free-perles'/'finite-count'/'replay.py')
    parser.add_argument('--family',type=Path,default=HERE.parent/'replay.py')
    parser.add_argument('--direct',action='store_true',help='Verify all 147 small-plane counts with Node.js.')
    parser.add_argument('--json',action='store_true',help='Print all coefficients in descending degree and the denominator.')
    args = parser.parse_args()
    table = verify(args.catalogue,args.geometry,args.family)
    if args.direct:
        words = lzma.decompress(args.catalogue.read_bytes()).decode('ascii').splitlines()
        selection = [(i,words[i]) for i in ROWS]
        cmd = ['node', str(args.family.parent/'enumerate.cjs'), '-', '--orbits']
        direct = json.loads(subprocess.check_output(cmd,input=json.dumps(selection),text=True))
        assert set(direct) == {'4','5','9','11','16','19','25'}
        for size, counts in direct.items():
            q = int(size)
            regime = 'char2' if q in (4,16) else 'char5' if q in (5,25) else 'generic'
            predicted = {str(i):evaluate(row[regime],q) for i,row in table.items()}
            assert {i:n for i,n in predicted.items() if n} == counts
            numerator, divisor = ((q*q+2*q-12,2) if regime == 'char2' else
                                  (q*q+2*q-3,4) if regime == 'char5' else (q*q+2*q-7,2))
            assert sum(counts.values()) * divisor == numerator
    if args.json:
        print(json.dumps(table))
    else:
        for i, regimes in table.items():
            print(i, *(regimes[k] for k in ('generic','char2','char5')))
