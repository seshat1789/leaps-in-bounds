"""Turn a four-realization membership census into lower bounds for 9--12 lines."""

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

GP = [3111341, 458563912, 45438888365, 6081237892789]
OLD = [465102958, 49583779910, 5016922446176, 485902308990568]
IRRATIONAL = 456115


def ceilings(n, d):
    return (n + d - 1) // d


def ways(s, v):
    # Positive-dimensional strata can be used repeatedly, vertices only once.
    # These are the first four terms of the expansion of
    # sum_k choose(r,k) (v)_k (s-v)^(r-k).
    return [s, s*s-v, s**3-3*v*s+2*v, s**4-6*v*s*s+8*v*s+3*v*v-6*v]


def shared_bins(counts):
    intersections = [0] + counts[:]
    for bit in (1, 2, 4, 8):
        for mask in range(1, 16):
            if not mask & bit:
                intersections[mask] += intersections[mask | bit]
    return intersections


def union_ways(bins, uniform):
    face, edge, vertex = [shared_bins(bins[start:start+15]) for start in (0,15,30)]
    result = [0] * 4
    for mask in range(1,16):
        s = face[mask] + edge[mask] + vertex[mask]
        t = ways(s, vertex[mask])
        sign = 1 if mask.bit_count() % 2 else -1
        for i in range(4):
            result[i] += sign * (t[i] - (face[mask]**(i+1) if uniform else 0))
    return result


def old_ways(s, v, union, uniform):
    result = ways(s,v)
    result[0] = union
    if uniform:
        result = [t - 442**(i+1) for i,t in enumerate(result)]
    return result


def endpoints(total):
    return [ceilings(t,math.perm(n,n-9)) + gp + (5 if n==9 else 1)
            for n,(t,gp) in enumerate(zip(total,GP,strict=True),9)]


def uint16(path):
    return (x for x, in struct.iter_unpack('<H', path.read_bytes()))


def aggregate(inputs, parents, histogram):
    tables = [uint16(inputs / filename) for filename in
              ('positive-orders.u16','generic.u16','union.u16','vertices.u16')]
    totals, baseline, raised = [0]*4,[0]*4,[0]*4
    count = near = irrational = rational = 0
    digest = hashlib.sha256()
    with parents.open('rb') as catalogue, histogram.open('rb') as source:
        for idx,(row,g,s,union,v) in enumerate(zip(catalogue,*tables,strict=True)):
            count += 1
            uniform = b'0' not in row.strip()
            old = old_ways(s,v,union,uniform)
            if idx == IRRATIONAL:
                assert (s,v,g) == (206,33,2)
                new = old
                irrational += 1
            else:
                line = next(source)
                digest.update(line.rstrip(b'\r\n')+b'\n')
                index,*bins = map(int,line.split())
                if index != idx or len(bins) != 45 or min(bins) < 0:
                    raise ValueError(f'Bad histogram at row {idx}')
                rational += 1
                if s == 0:
                    near += 1
                    continue
                new = union_ways(bins,uniform)
            for i,(before,after) in enumerate(zip(old,new,strict=True)):
                assert before >= 0 and after >= 0
                baseline[i] += ceilings(before,g)
                totals[i] += ceilings(max(before,after),g)
                raised[i] += after > before
        if source.read(1):
            raise ValueError('Trailing histogram rows')
    assert (count,rational,irrational,near) == (460779,460778,1,1)
    assert endpoints(baseline) == OLD
    return dict(rows=count,rational=rational,near_pencils=near, improved_parents=raised,
                histogram_sha256_lf=digest.hexdigest(), baseline=OLD,
                labeled_parent_orbit_lower=totals, lower=endpoints(totals))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old_cache',type=Path)
    parser.add_argument('parent_signs',type=Path)
    parser.add_argument('histogram',type=Path)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    result = json.dumps(aggregate(args.old_cache,args.parent_signs,args.histogram),indent=2)
    if args.output:
        args.output.write_text(result+'\n')
    print(result)
