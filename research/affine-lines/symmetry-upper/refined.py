"""Combine refined signed-history bins with projective automorphism charges."""
import argparse
import hashlib
import json
from fractions import Fraction
from math import comb, factorial
from pathlib import Path

def read_text(path, expected):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(data).hexdigest() == expected, path
    return data.decode('ascii')

def longest(word):
    counts = {}
    t = 0
    for c in range(2,9):
        for b in range(1,c):
            for a in range(b):
                if word[t] == '0':
                    for pair in ((a,b),(a,c),(b,c)):
                        counts[pair] = counts.get(pair,0) + 1
                t += 1
    return 2 + max(counts.values(),default=0)

from functools import lru_cache

@lru_cache(maxsize=None)
def sorting_orders(p):
    moves = [i for i in range(len(p)-1) if p[i]<p[i+1]]
    if not moves:
        return 1
    return sum(sorting_orders(p[:i]+(p[i+1],p[i])+p[i+2:]) for i in moves)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('bins','sectors','actions','parents'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    levels = json.loads(read_text(args.bins,'5033be5f43b93bd1f94df94baf2a7cfc5fba9405c01013a21c535a721b1d834d'))
    signed = read_text(args.actions,'bef6911dede89d95dcf8b811f7cbd41c40dbd0918a64c53858c761e942a279d5')
    words = read_text(args.parents,'57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd')
    data = read_text(args.sectors,'2d4ac76ae60a128cb2ec1b529ad876e302265739dedcc6426a3d2797d1b3d371')
    weights = {}
    for line in signed.splitlines():
        idx,order,codes = line.split()
        perms = {tuple((ord(c)-65)%9 for c in code) for code in codes.split(',')}
        assert len(perms)==int(order)
        value = Fraction()
        for p in perms:
            f = sum(i==p[i] for i in range(9))
            if f<9 and all(p[p[i]]==i for i in range(9)):
                value += Fraction(36*f,(11-f)*len(perms))
        weights[int(idx)] = value
    nine = {j:[0,Fraction()] for j in range(2,9)}
    flat_cache = {}
    for i,(word,row) in enumerate(zip(words.splitlines(),data.splitlines(),strict=True)):
        idx,e,_,_ = map(int,row.split())
        assert i==idx
        zeros = word.replace('-','+')
        if zeros not in flat_cache:
            flat_cache[zeros]=longest(zeros)
        v = nine[flat_cache[zeros]]
        v[0] += e
        v[1] += e*weights.get(i,0)
    results = {}
    for n in (10,11,12):
        k = n-1
        N = n+1
        workload = levels[str(n)]
        prev = nine if n==10 else {int(t):v for t,v in levels[str(n-1)].items()}
        options = {}
        for cutoff in range(4,9):
            identity = sum(Fraction(workload[str(j)][1],144) for j in range(2,cutoff))
            identity /= comb(n,9)*factorial(n-9)
            ec = sum(prev[j][0] for j in range(2,cutoff))
            long_cycles = Fraction(k*(k-1)*ec,4)
            invol = Fraction()
            for j in range(2,cutoff):
                f = j+1
                if (N-f)%2:
                    f-=1
                invol += nine[j][1] if n==10 else Fraction(4*k*f,N-f)*prev[j][0]
            rich = Fraction(1)
            for m in range(cutoff,N):
                finite = N-m
                d = comb(finite,2)
                if finite<=7:
                    # Count reduced words of the reverse permutation by adjacent swaps.
                    cap = N*sorting_orders(tuple(range(finite)))*2**max(d-1,0)*comb(m+2*d,m)
                else:
                    cap = None
                if m<=7:
                    mass = Fraction(workload[str(m)][1],144*factorial(n-8)*comb(N-m,9-m))
                    history_cap = 2*n*N*mass
                    cap = history_cap if cap is None else min(cap,history_cap)
                assert cap is not None
                rich += cap
            upper = identity+long_cycles+invol+rich
            options[cutoff]=dict(identity=str(identity), long_cycles=str(long_cycles),involutions=str(invol),rich=str(rich),upper=int(upper))
        chosen = min(options,key=lambda c:options[c]['upper'])
        results[n]=dict(cutoff=chosen,upper=options[chosen]['upper'],options=options)
    print(json.dumps(results,indent=2))
if __name__=='__main__':
    main()
