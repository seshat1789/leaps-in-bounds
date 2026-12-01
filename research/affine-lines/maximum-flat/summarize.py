"""Verify the marked counts by longest projective flat against the FMM control."""
import argparse
from collections import Counter
from functools import cache
import hashlib
import itertools
import json
from pathlib import Path

TRIPLES = [tuple(indices) for indices in sorted(itertools.combinations(range(9),3),key=lambda t:t[::-1])]

@cache
def longest(zero_positions):
    pair_degree = Counter(p for t in zero_positions for p in itertools.combinations(TRIPLES[t],2))
    return 2+max(pair_degree.values(),default=0)

def independent_nine_catalog(cache_dir):
    observed=Counter()
    for catalogue in ('positive','negative'):
        nontrivial={}
        with (cache_dir/(catalogue+'-actions.txt')).open() as stream:
            for row in stream:
                num,order,words=row.split()
                perms={tuple((ord(c)-65)%9 for c in word) for word in words.split(',')}
                assert len(perms)==int(order)
                nontrivial[int(num)]=len({frozenset(p[i] for p in perms) for i in range(9)})
        with (cache_dir/(catalogue+'-parents.txt')).open() as stream:
            for i,word in enumerate(stream):
                maximum=longest(tuple(j for j,c in enumerate(word.strip()) if c=='0'))
                observed[maximum]+=nontrivial.get(i,9)
    return observed

def counts(path):
    bins=Counter()
    digest=hashlib.sha256()
    rows=0
    with path.open('rb') as stream:
        for line in stream:
            i,m,same,promoted=map(int,line.split())
            assert i==rows and min(same,promoted)>=0
            bins[m]+=same
            bins[m+1]+=promoted
            digest.update(line.rstrip(b'\r\n')+b'\n')
            rows+=1
    return bins,dict(rows=rows,sha256_lf=digest.hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue_cache',type=Path)
    p.add_argument('streams',type=Path)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    combined=Counter()
    references={}
    for label in ('eight','positive','negative'):
        c,ref=counts(a.streams/(label+'.txt'))
        references[label]=ref
        if label=='eight':
            c[8]+=1
            independent=independent_nine_catalog(a.catalogue_cache)
            assert c==independent
            assert sum(c.values())==4134939
            control=dict(sorted(c.items()))
        else:
            combined.update(c)
    combined[9]+=1
    assert sum(combined.values())==950314211
    long_counts=[combined[m] for m in range(5,10)]
    assert long_counts==[3245770,36206,356,11,2]
    r=dict(affine8_rank3=control,affine9_rank3=dict(sorted(combined.items())),
           affine9_rank3_long_flat=sum(long_counts),affine9_rank2=1,stream_checks=references)
    s=json.dumps(r,indent=2)
    print(s)
    if a.output:a.output.write_text(s+'\n',encoding='utf-8')

if __name__=='__main__':
    main()
