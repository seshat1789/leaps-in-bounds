"""Find all possible single nonsimple lines of a rank-three coarsening."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from verify_seeds import LABELS, TRIPLES, terms, verify


def bits(labels):
    return sum(1 << (i-1) for i in labels)


def flats_and_proof(record):
    values = [1 if c=='+' else -1 for c in record['chi']]
    universe = (1<<10)-1
    legal = [mask.bit_count() in range(3,10) for mask in range(1<<10)]
    for p in LABELS:
        for abcd in combinations([q for q in LABELS if q!=p],4):
            gp = terms(values,p,*abcd)
            balance=sum(s for _,s in gp)
            assert abs(balance)==1
            # Killing a minority bracket alone would violate this relation.
            # With p and three other labels on the flat, all products vanish.
            # Enumerate the masks containing one minority bracket while
            # excluding the two complementary old elements in this relation.
            free = universe ^ bits((p,*abcd))
            for variables,sgn in gp:
                if sgn != -balance: continue
                middle = [bits(TRIPLES[v]) for v in variables]
                subset = free
                while True:
                    for m in middle:
                        legal[subset|m]=False
                    if not subset: break
                    subset = (subset-1)&free
    kept, thirds = set(),set()
    for row in record['bfp']:
        p, = row['L']
        gp = terms(values,p,*row['abcd'])
        hi,lo=row['big'],row['small']
        kept.update(gp[hi][0]); kept.update(gp[lo][0])
        thirds.add(gp[3-hi-lo][0])
    return [i for i in range(len(legal)) if legal[i]], sorted(kept), sorted(thirds)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args()
    rows=[]
    for r in map(json.loads,args.source.read_bytes().splitlines()):
        verify(r)
        flats,protected,strict=flats_and_proof(r)
        rows.append(dict(chi=r['chi'],flats=flats,protected=protected,strict=strict))
    args.output.write_bytes((json.dumps(rows)+'\n').encode())
    print('flat ranges by cardinality:',[(k,min(sum(m.bit_count()==k for m in r['flats']) for r in rows),
        max(sum(m.bit_count()==k for m in r['flats']) for r in rows)) for k in range(3,10)])
