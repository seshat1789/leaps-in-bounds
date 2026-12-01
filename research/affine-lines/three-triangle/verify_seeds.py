"""Verify exact biquadratic-final-polynomial contradictions on signed brackets."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

LABELS = tuple(range(1,11))
TRIPLES = sorted(combinations(LABELS,3),key=lambda t:t[::-1])
INDEX = {t:i for i,t in enumerate(TRIPLES)}
EXPECTED = 'f7285e0a360fe2a76d5a5ba3623519d2d103d0a473fcd8b39e514fc509e062b4'


def bracket(values, *vertices):
    key = tuple(sorted(vertices))
    if len(set(key))!=3:
        raise ValueError('Repeated bracket index')
    inversions = sum(a>b for a,b in combinations(vertices,2))
    return INDEX[key], values[INDEX[key]] * (-1 if inversions%2 else 1)


def terms(values,p,a,b,c,d):
    result = []
    for (i,j,k,l),sgn in [((a,b,c,d),1),((a,c,b,d),-1),((a,d,b,c),1)]:
        i1,s1 = bracket(values,p,i,j)
        i2,s2 = bracket(values,p,k,l)
        result.append(((i1,i2),s1*s2*sgn))
    return result


def verify(record):
    signs = record['chi']
    if len(signs)!=120 or set(signs)!={'+','-'} or (record['n'],record['r'])!=(10,3):
        raise ValueError('Not a uniform 10-point input')
    values = [1 if s=='+' else -1 for s in signs]
    exponents = Counter()
    protected = set()
    comparison_count = 0
    for proof in record['bfp']:
        p, = proof['L']
        a,b,c,d = proof['abcd']
        if len({p,a,b,c,d})!=5:
            raise ValueError('Invalid Grassmann–Plücker instance')
        terms3 = terms(values,p,a,b,c,d)
        high,low,w = proof['big'],proof['small'],proof['w']
        if {high,low} not in ({0,1},{1,2},{0,2}) or type(w) is not int or w<=0:
            raise ValueError('Invalid strict inequality')
        other = 3-high-low
        if terms3[high][1] == terms3[low][1] or terms3[low][1]!=terms3[other][1]:
            raise ValueError(f'Signs do not imply the supplied strict inequality: {proof}')
        for i in terms3[high][0]:
            exponents[i] += w
            protected.add(i)
        for i in terms3[low][0]:
            exponents[i] -= w
            protected.add(i)
        comparison_count += 1
    if comparison_count==0 or any(exponents.values()):
        raise ValueError('Product of inequalities failed to cancel')
    return comparison_count,len(protected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    args = parser.parse_args()
    content = args.source.read_bytes()
    assert sha256(content).hexdigest()==EXPECTED
    records = list(map(json.loads,content.splitlines()))
    out = [verify(r) for r in records]
    assert len(records)==len({r['chi'] for r in records})==242
    print(len(out),'integer contradictions verified;',sum(n for n,_ in out),'relations;',
          min(n for _,n in out),'to',max(n for _,n in out),'protected triples')
