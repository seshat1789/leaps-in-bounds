"""Check each accepted signed integer matrix and the complementary type stream."""
import argparse
from itertools import combinations
from pathlib import Path
T=sorted(combinations(range(10),3),key=lambda t:t[::-1])
def check(source,coords,pending):
    remaining=bytearray()
    totals=[[0,0],[0,0]]
    with source.open('rb') as src,coords.open() as mat:
        while raw:=src.read(26):
            if len(raw)!=26:
                raise ValueError('Partial class record')
            text=mat.readline().strip()
            if text=='?':
                remaining.extend(raw)
                continue
            values=list(map(int,text.split()))
            if len(values)!=30:
                raise ValueError('Expected ten homogeneous points')
            points=[values[i:i+3] for i in range(0,30,3)]
            for n,(a,b,c) in enumerate(T):
                x,y,z=points[a];u,v,w=points[b];p,q,r=points[c]
                d=x*v*r+y*w*p+z*u*q-z*v*p-y*u*r-x*w*q
                wanted=raw[n//5]//3**(4-n%5)%3-1
                if ((d>0)-(d<0))!=wanted:
                    raise ValueError(f'Signed determinant mismatch at {n}')
            totals[raw[25]][0]+=1
            totals[raw[25]][1]+=raw[24]
        if mat.readline():
            raise ValueError('Trailing matrices')
    if bytes(remaining)!=pending.read_bytes():
        raise ValueError('Incomplete unresolved signed stream')
    return totals
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('source','coordinates','remaining'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(check(a.source,a.coordinates,a.remaining))
