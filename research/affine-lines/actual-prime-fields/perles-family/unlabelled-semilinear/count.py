"""Count unlabelled semilinear orbits without enumerating the finite plane."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import lzma
from math import isqrt
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ROWS = (3671,3672,3674,3675,3676,3677,3678,3680,4412,4532,4565,
        4596,4599,4600,4724,4799,4821,4939,4942,6787,6797)
MULTIPLE = {3680,4600,4942,6797}
# The cycle maps the four horizon directions and their four outer affine points in tandem.
ROTATE = (2,3,1,0,4,7,8,6,5)


def divisors(n):
    low = [k for k in range(1,isqrt(n)+1) if n%k == 0]
    return low + [n//k for k in reversed(low) if k*k != n]


class Arrangement:
    def __init__(self, archive, geometry_file, family_file):
        g, f = (runpy.run_path(str(path)) for path in (geometry_file,family_file))
        data = archive.read_bytes()
        assert sha256(data).hexdigest() == f['SOURCE_HASH']
        words = lzma.decompress(data).decode('ascii').splitlines()
        core, point_sets, pairs = f['chart'](g)
        self.row = {}
        for i in ROWS:
            for mask in f['masks_for_row'](words[i],core,pairs):
                assert mask not in self.row
                self.row[mask] = i
        line_ids = {frozenset(vertices):i for i,vertices in enumerate(point_sets)}
        first = tuple(line_ids[frozenset(ROTATE[i] for i in vertices)] for vertices in point_sets)
        identity = tuple(range(15))
        self.perms = [identity]
        for j in range(3):
            self.perms.append(tuple(first[k] for k in self.perms[-1]))
        assert tuple(first[k] for k in self.perms[-1]) == identity
        base = {frozenset(i for i,vertices in enumerate(point_sets) if k in vertices)
                for k in range(9)}
        lines = g['secants']()
        minors = {ids:g['det'](*(lines[i] for i in ids)) for ids in combinations(range(15),3)}
        zero = g['ZERO']
        tests = list(minors.values()) + [v for a,b,c in lines for v in (a+b,a-b,c)]
        assert {p for x in tests if x != zero for p in g['prime_divisors'](x.norm())} == {2,5}
        self.regimes = {}
        for name, test in [('ordinary',lambda x:x==zero),
                           ('two',lambda x:x.a%2 == x.b%2 == 0),
                           ('five',lambda x:(x.a+3*x.b)%5 == 0)]:
            # No secant is the diagonal (otherwise both restricted coefficients vanish).
            assert all(not (test(a+b) and test(c)) for a,b,c in lines)
            groups = f['intersections'](lines,minors,test)
            assert base <= groups
            self.regimes[name] = (base,groups,
                                  [(test(c),test(a+b),test(a-b)) for a,b,c in lines])


def fixed_space(s, power, regime, incidences=None):
    """Fixed projective points in the whole plane or on a stable secant."""
    if power == 0:
        return s*s+s+1 if incidences is None else s+1
    if power == 2:
        odd = regime != 'two'
        return s+1+int(odd) if incidences is None else 1+int(odd and incidences[2])
    assert regime == 'five'
    return 3 if incidences is None else sum(incidences)


def fixed_lift(arr, s, m, j, regime):
    base, groups, incidences = arr.regimes[regime]
    perm = arr.perms[j]
    power = (j*m)%4
    stable = [mask for mask in groups if frozenset(perm[i] for i in mask) == mask]
    counts = Counter(arr.row[mask] for mask in stable if mask not in base)
    on_lines = len(stable)
    for i,k in enumerate(perm):
        if i != k:
            continue
        singles = fixed_space(s,power,regime,incidences[i]) - sum(i in mask for mask in stable)
        assert singles >= 0
        counts[arr.row[frozenset([i])]] += singles
        on_lines += singles
    free = fixed_space(s,power,regime) - on_lines
    assert free >= 0
    counts[arr.row[frozenset()]] += free
    return counts


def classify(arr, p, e):
    """Return counts of Frobenius cycles on the unlabelled PGL classes, by cycle length."""
    ds = divisors(e)
    split = p%5 in (1,4)
    if p != 5 and not split and e%2:
        return {i:{} for i in ROWS}
    regime = {2:'two',5:'five'}.get(p,'ordinary')
    exact = {i:{} for i in ROWS}
    for d in ds:
        if p == 5:
            lifts = (0,1,2,3)
        elif not split and d%2:
            lifts = (1,3)
        else:
            lifts = (0,2)
        fixed = Counter()
        for j in lifts:
            fixed.update(fixed_lift(arr,p**d,e//d,j,regime))
        for i in ROWS:
            n, remainder = divmod(fixed[i],len(lifts))
            assert remainder == 0
            # Multiply deletable rows have a single unmarked PGL orbit in all admitting fields.
            if i in MULTIPLE:
                n = int(i == 6797 or p == 2)
            count = n - sum(v for k,v in exact[i].items() if d%k == 0)
            assert count >= 0 and count%d == 0
            exact[i][d] = count
    return {i:{k:v//k for k,v in counts.items() if v} for i,counts in exact.items()}


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('prime',type=int)
    parser.add_argument('exponent',type=int)
    parser.add_argument('--direct',action='store_true',help='Cross-check the complete cycle spectra on twelve small planes with Node.js.')
    parser.add_argument('--extended',action='store_true',help='Also check PG(2,625) (implies --direct).')
    parser.add_argument('--row',type=int,choices=ROWS)
    parser.add_argument('--geometry',type=Path,default=HERE.parents[1]/'free-perles'/'finite-count'/'replay.py')
    parser.add_argument('--family',type=Path,default=HERE.parent/'replay.py')
    args = parser.parse_args()
    p,e = args.prime,args.exponent
    if p < 2 or e < 1 or any(p%k == 0 for k in range(2,isqrt(p)+1)):
        parser.error('Supply a prime characteristic and a positive degree.')
    arrangement = Arrangement(args.catalogue,args.geometry,args.family)
    table = classify(arrangement,p,e)
    if args.direct or args.extended:
        words = lzma.decompress(args.catalogue.read_bytes()).decode('ascii').splitlines()
        selection = [(i,words[i]) for i in ROWS]
        cmd = ['node',str(HERE/'direct.cjs')]
        if args.extended:
            cmd.append('--extended')
        results = json.loads(subprocess.check_output(cmd,input=json.dumps(selection),text=True))
        fields = {4,5,9,11,16,19,25,49,64,81,121,125} | ({625} if args.extended else set())
        assert {result['q'] for result in results} == fields
        for result in results:
            other = classify(arrangement,result['p'],result['degree'])
            for i,dist in other.items():
                assert sum(dist.values()) == result['semilinear'][str(i)]
                assert sum(k*n for k,n in dist.items()) == result['linear'][str(i)]
                assert {str(k):n for k,n in dist.items()} == result['spectrum'][str(i)]
    selected = ROWS if args.row is None else [args.row]
    result = {i:{'semilinear_orbits':sum(table[i].values()),'orbits_by_frobenius_length':table[i]}
              for i in selected}
    print(json.dumps(result,indent=2))
