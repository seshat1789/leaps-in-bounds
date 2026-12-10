"""Label-preserving PGL realization counts for the 21 ten-point Perles extension types."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
import lzma
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROWS = (3671,3672,3674,3675,3676,3677,3678,3680,4412,4532,4565,
        4596,4599,4600,4724,4799,4821,4939,4942,6787,6797)


def verify(archive, geometry_file, family_file, frames_file):
    geom, family, frames = (runpy.run_path(str(f)) for f in (geometry_file,family_file,frames_file))
    data = archive.read_bytes()
    assert sha256(data).hexdigest() == family['SOURCE_HASH']
    words = lzma.decompress(data).decode('ascii').splitlines()
    def zeros(i):
        return {tri for tri,c in zip(family['ALL_TRIPLES'],words[i]) if c == '0'}
    core, point_sets, pairs = family['chart'](geom)
    lines = geom['secants']()
    zero = geom['ZERO']
    minors = {ids:geom['det'](*(lines[i] for i in ids)) for ids in combinations(range(15),3)}
    assert {p for x in minors.values() if x != zero for p in geom['prime_divisors'](x.norm())} == {2,5}
    regimes = {}
    for name, root_count, h, test in [
        ('generic',2,2,lambda x: x == zero),
        ('char2',2,2,lambda x: x.a%2 == x.b%2 == 0),
        ('char5',1,4,lambda x: (x.a+3*x.b)%5 == 0)
    ]:
        groups = family['intersections'](lines,minors,test)
        regimes[name] = (root_count,h,family['strata'](point_sets,groups))
    iso = frames['incidence_matches']
    reference = zeros(3671)  # Perles base with one additional isolated triple-incidence vertex.
    result = {}
    for row in ROWS:
        edges = zeros(row)
        automorphisms = iso(edges,edges)
        deletions = sum(iso(reference, {tri for tri in edges if i not in tri}, first_only=True)
                        for i in range(10))
        masks = family['masks_for_row'](words[row],core,pairs)
        counts = {}
        for regime, (roots,h,strata) in regimes.items():
            individual = [strata.get(mask,(0,0,0)) for mask in masks]
            # Every identification of a fixed labelled deletion yields the same polynomial.
            assert len(set(individual)) == 1
            by_chart = [n*roots for n in individual[0]]
            placements = list(map(sum,zip(*individual)))
            assert [v*h*deletions for v in by_chart] == [n*automorphisms for n in placements]
            counts[regime] = by_chart
        result[row] = {'automorphisms':automorphisms,'deletions':deletions,'counts':counts}
    factor_four = {i for i,v in result.items() if v['automorphisms'] == 4*v['deletions']}
    factor_two = {i for i,v in result.items() if v['automorphisms'] == 2*v['deletions']}
    assert factor_four == {3671,3680,6787,6797} and factor_two == {3672,3675,3677,4724}
    assert all(v['automorphisms'] == v['deletions'] for i,v in result.items()
               if i not in factor_four | factor_two)
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    parser.add_argument('--geometry',type=Path,default=HERE.parents[1]/'free-perles'/'finite-count'/'replay.py')
    parser.add_argument('--family',type=Path,default=HERE.parent/'replay.py')
    parser.add_argument('--frames',type=Path,default=HERE.parent/'exceptional'/'orbits'/'frames.py')
    parser.add_argument('--json',action='store_true')
    args = parser.parse_args()
    table = verify(args.catalogue,args.geometry,args.family,args.frames)
    if args.json:
        print(json.dumps(table))
    else:
        for i, contents in table.items():
            print(i,contents['automorphisms'],contents['deletions'],
                  *(contents['counts'][r] for r in ('generic','char2','char5')))
