"""List individually collapsible triangles of certified uniform obstructions."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from verify_seeds import LABELS, TRIPLES, terms, verify


def triangle_indices(chi):
    values = [1 if c=='+' else -1 for c in chi]
    mutable = set(range(len(TRIPLES)))
    for p in LABELS:
        for abcd in combinations([q for q in LABELS if q!=p],4):
            relation = terms(values,p,*abcd)
            balance = sum(sign for _,sign in relation)
            if abs(balance)!=1:
                raise ValueError('Invalid uniform oriented matroid')
            for variables,sign in relation:
                if sign == -balance:
                    mutable.difference_update(variables)
    return sorted(mutable)


def count_subsets(indices):
    triples = [set(TRIPLES[t]) for t in indices]
    compatible = [sum(1<<j for j in range(i+1,len(indices)) if len(triples[i]&triples[j])<2)
                  for i in range(len(indices))]
    def visit(left):
        if not left:
            return 1
        flag = left & -left
        return visit(left ^ flag) + visit(left & compatible[flag.bit_length()-1])
    return visit((1<<len(indices))-1)-1


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    args = p.parse_args()
    rows = []
    for s in map(json.loads,args.source.read_bytes().splitlines()):
        verify(s)
        faces = triangle_indices(s['chi'])
        rows.append(dict(chi=s['chi'],triangles=faces,subsets=count_subsets(faces)))
    data = (json.dumps(rows)+'\n').encode()
    args.output.write_bytes(data)
    print(len(rows),'seeds;',sum(r['subsets'] for r in rows),'nonempty subsets;',
          min(len(r['triangles']) for r in rows),'to',max(len(r['triangles']) for r in rows),'triangles')
