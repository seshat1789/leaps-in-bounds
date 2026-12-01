"""Verify the low-triple distribution from its per-parent orbit streams."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json

def verify(cache,streams):
    direct=Counter()
    for label in ('positive','negative'):
        sizes={}
        with (cache/(label+'-actions.txt')).open() as f:
            for line in f:
                num,order,words=line.split()
                perm={tuple((ord(c)-65)%9 for c in w) for w in words.split(',')}
                assert len(perm)==int(order)
                sizes[int(num)]=len({frozenset(p[i] for p in perm) for i in range(9)})
        with (cache/(label+'-parents.txt')).open() as f:
            for i,line in enumerate(f):
                z=line.count('0')
                if z<=3:direct[z]+=sizes.get(i,9)
    receipts={}
    total=[0]*4
    for label in ('eight','positive','negative'):
        sums=[0]*4
        h=hashlib.sha256()
        prev=-1
        with (streams/('sparse-'+label+'.txt')).open('rb') as f:
            for line in f:
                h.update(line.rstrip(b'\r\n')+b'\n')
                i,*counts=map(int,line.split())
                assert i>prev and len(counts)==4
                prev=i
                sums=[a+b for a,b in zip(sums,counts)]
        if label=='eight':
            assert sums==[direct[i] for i in range(4)]
        else:total=[a+b for a,b in zip(total,sums)]
        receipts[label]=dict(counts=sums,sha256_lf=h.hexdigest())
    return dict(control_affine8=[direct[i] for i in range(4)],abstract_affine9=total,streams=receipts)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path);p.add_argument('streams',type=Path)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    s=json.dumps(verify(a.cache,a.streams),indent=2)
    print(s)
    if a.output:a.output.write_text(s+'\n')
