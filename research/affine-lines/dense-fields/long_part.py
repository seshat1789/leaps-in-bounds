"""Include every long-flat class in the same weight-at-least-twelve sector."""
from base64 import b64decode
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import argparse
import json
from pathlib import Path

TRIPLES = sorted(combinations(range(10), 3), key=lambda t: t[::-1])
DIGITS = [''.join('-0+'[(n//3**j)%3] for j in (4,3,2,1,0)) for n in range(243)]
ZEROES = [[i for i,x in enumerate(s) if x=='0'] for s in DIGITS]

@lru_cache(maxsize=16384)
def shape(zeros):
    joins={}
    for j in zeros:
        t=TRIPLES[j]
        mask=sum(1<<p for p in t)
        for a,b in combinations(t,2):
            joins[a,b]=joins.get((a,b),0)|mask
    sizes=tuple(sorted(m.bit_count() for m in set(joins.values())))
    return sizes

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('long_classes',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    data=a.long_classes.read_bytes()
    if sha256(data).hexdigest()!='97fc531774a4c963daa99420c258d48c9ddd3da69b3e620f79bdf591947b3a8f':
        raise ValueError('Different long-flat classification')
    counts=Counter()
    selected=[]
    for line in data.decode('ascii').splitlines():
        key,largest,mark,field=line.split()
        counts[field]+=1
        if key=='near-pencil':
            assert (largest,mark,field)==('9','2','rational')
            continue  # Nine points on one line have weight seven.
        vals=b64decode(key,validate=True)
        zeros=tuple(5*j+i for j,b in enumerate(vals) for i in ZEROES[b])
        sizes=shape(zeros)
        assert len(vals)==24 and max(sizes)==int(largest)>=5
        weight=sum(s-2 for s in sizes)
        if weight>=12:
            selected.append(dict(word=''.join(DIGITS[b] for b in vals),marks=int(mark),
                                 field=field,sizes=sizes,weight=weight))
    assert counts=={'rational':328590,'quadratic':4,'nonreal':207}
    a.out.write_bytes((''.join(json.dumps(r,separators=(',',':'))+'\n' for r in selected)).encode())
    print(len(selected),'long-flat classes with incidence weight at least twelve')

if __name__=='__main__':main()
