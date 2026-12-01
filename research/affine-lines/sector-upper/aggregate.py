"""Integer bounds from the per-parent contractible-sector occupancy census."""
from collections import Counter
import json
from itertools import combinations
from math import comb, factorial, isqrt, lcm, prod
import struct
from pathlib import Path
import sys

def root3(x):
    y=1<<((x.bit_length()+2)//3)
    while True:
        t=(2*y+x//(y*y))//3
        if t>=y: return y
        y=t

def moments(e,s,r):
    d=r-1
    # Fractions of an extremizing distribution are stored in units of 1/210
    # (lcm of the allowed support sizes 5,6,7).
    pairs=e*(e-1)
    left=210*s
    at7=min(210*min(18*e,pairs),left//7)
    left-=7*at7
    at6=min(210*min(102*e,pairs)-at7,left//6)
    left-=6*at6
    at5=left//5
    assert left%5==0 and at7+at6+at5<=210*pairs
    vals=[]
    for k in range(d):
        lo=1+2*k
        v=210*(e*(4*(9+k))**d+pairs*lo**d)
        for t,weight in ((5,at5),(6,at6),(7,at7)):
            v+=weight*((lo+2*t)**d-lo**d)
        vals.append(v)
    power=prod(v**(d-k) for k,v in enumerate(vals))
    den=210**(r*d//2)
    q=power//den
    return q if d==1 else isqrt(q) if d==2 else root3(q)

def largest_line(word):
    hits=[2]*36
    for ch,(a,b,c) in zip(word,TRIPLES):
        if ch=='0':
            for pair in ((a,b),(a,c),(b,c)):
                hits[PAIR[pair]]+=1
    return max(hits)

PAIR={v:i for i,v in enumerate(combinations(range(9),2))}
TRIPLES=[(a,b,c) for c in range(2,9) for b in range(1,c) for a in range(b)]
def run(occupancy,parents,orders,baseline):
    if Path(orders).suffix==".txt":
        groups=[1]*460779
        for line in Path(orders).read_text().splitlines():
            index,order,_actions=line.split()
            groups[int(index)]=int(order)
    else:
        groups=struct.unpack('<460779H',Path(orders).read_bytes())
    common=lcm(*set(groups))
    stats={n:Counter() for n in (10,11,12)}
    with open(occupancy) as inp, open(parents) as members, open(baseline) as earlier:
        for i,(row,word,g,base) in enumerate(zip(inp,members,groups,earlier,strict=True)):
            j,e,f,s=map(int,row.split())
            assert (i,e,f)==tuple(map(int,base.split())) and j==i and 0<=s<=7*e*(e-1)
            largest=largest_line(word.strip())
            for n,h in stats.items():
                b=moments(e,s,n-8)
                possibly_bad=(largest>=18-n)
                key='bad' if possibly_bad else 'good'
                h[key]+=b
                h[key+'weighted']+=b*(common//g)
    out={}
    for n,h in stats.items():
        raw=comb(n,9)*factorial(n-9)
        low=comb(n-1,8)*factorial(n-9)
        min_good=-(-raw//(2*n))
        min_bad=-(-low//(2*n))
        first=(h['good']*min_bad+h['bad']*min_good)//(min_good*min_bad)
        second=(2*n*(h['goodweighted']*low+h['badweighted']*raw))//(common*raw*low)
        out[n]=dict(weighted=2+second,marking_orbits=2+first,upper=2+min(first,second), histories=dict(h),groupLCM=common)
    return out
if __name__=='__main__':
    print(json.dumps(run(*sys.argv[1:]),indent=2))
