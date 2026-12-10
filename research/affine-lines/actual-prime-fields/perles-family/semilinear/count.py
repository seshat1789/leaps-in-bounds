"""Label-preserving semilinear realization counts and minimal field degrees for Perles rows."""
import argparse
from itertools import combinations
import json
import lzma
from math import isqrt
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent


def divisors(n):
    low = [k for k in range(1,isqrt(n)+1) if n%k == 0]
    return low + [n//k for k in reversed(low) if k*k != n]


def labelled_count(row, prime, degree):
    if prime != 5 and prime%5 not in (1,4) and degree%2:
        return 0
    q = prime**degree
    regime = {2:'char2',5:'char5'}.get(prime,'generic')
    a,b,c = row['counts'][regime]
    return a*q*q+b*q+c


def spectrum(row, prime, exponent):
    # An orbit of length d contains d labelled linear classes of exact degree d.
    exact, orbits = {}, {}
    for d in divisors(exponent):
        exact[d] = labelled_count(row,prime,d) - sum(n for k,n in exact.items() if d%k == 0)
        n, remainder = divmod(exact[d],d)
        assert not remainder and n >= 0
        if n:
            orbits[d] = n
    assert sum(d*n for d,n in orbits.items()) == labelled_count(row,prime,exponent)
    return orbits


def direct_check(archive, table, geometry_path, family_path):
    geometry, family = (runpy.run_path(str(f)) for f in (geometry_path,family_path))
    core, point_sets, pair_reps = family['chart'](geometry)
    words = lzma.decompress(archive.read_bytes()).decode('ascii').splitlines()
    pairs = list(combinations(range(9),2))
    targets = {}
    for i in table:
        masks = family['masks_for_row'](words[i],core,pair_reps)
        chosen = min(tuple(sorted(mask)) for mask in masks)
        selected = {pair for h in chosen for pair in combinations(point_sets[h],2)}
        bits = ''.join('1' if pair in selected else '0' for pair in pairs)
        assert bits not in targets
        targets[bits] = i
    cmd = ['node', str(HERE/'frobenius.cjs')]
    result = json.loads(subprocess.check_output(cmd,input=json.dumps(targets),text=True))
    for p,e in [(2,2),(3,2),(2,4),(5,2),(3,4)]:
        expected = {}
        for i,row in table.items():
            counts = spectrum(row,p,e)
            if counts:
                expected[str(i)] = {str(d):n for d,n in counts.items()}
        assert result[str(p**e)] == expected, p**e


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('prime',type=int)
    parser.add_argument('exponent',type=int)
    parser.add_argument('--row',type=int)
    parser.add_argument('--direct',action='store_true',help='Reproduce the five small-field checks with Node.js.')
    parser.add_argument('--labels',type=Path,default=HERE.parent/'labelled'/'labels.py')
    parser.add_argument('--geometry',type=Path,default=HERE.parents[1]/'free-perles'/'finite-count'/'replay.py')
    parser.add_argument('--family',type=Path,default=HERE.parent/'replay.py')
    parser.add_argument('--frames',type=Path,default=HERE.parent/'exceptional'/'orbits'/'frames.py')
    args = parser.parse_args()
    p,e = args.prime,args.exponent
    if p < 2 or e < 1 or any(p%k == 0 for k in range(2,isqrt(p)+1)):
        parser.error('Supply a prime characteristic and a positive degree.')
    table = runpy.run_path(str(args.labels))['verify'](args.catalogue,args.geometry,args.family,args.frames)
    if args.row is not None and args.row not in table:
        parser.error('Choose one of the 21 field-realizable catalogue rows.')
    if args.direct:
        direct_check(args.catalogue,table,args.geometry,args.family)
    output = {}
    for i in ([args.row] if args.row is not None else table):
        counts = spectrum(table[i],p,e)
        output[i] = {'semilinear_orbits':sum(counts.values()),'orbits_by_minimal_degree':counts}
    print(json.dumps(output,indent=2))
