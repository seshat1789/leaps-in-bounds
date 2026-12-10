"""Exhaust the bounded denominator search for the displayed strict template."""
from math import gcd, isqrt, lcm

def valid_triples(d):
    for a in range(d//2 + 1, d):
        for h in range(1, (d-1)//2+1):
            square = d*d - a*a - h*h
            if square <= 0:
                continue
            b = isqrt(square)
            if b*b != square or gcd(gcd(a, b), h) != 1:
                continue
            if a+b >= d or 4*a*a >= 3*d*d or 2*(a*b+h*h) >= d*d:
                continue
            yield a, b, h

hits = [(d,a,b,h) for d in range(1,269) for a,b,h in valid_triples(d)]
best_denominator = min(d for d,_,_,_ in hits)
best_common = min(lcm(4,d) for d,_,_,_ in hits)
assert [r for r in hits if r[0] == best_denominator] == [(67,58,6,33)]
assert [r for r in hits if lcm(4,r[0]) == best_common] == [(67,58,6,33)]
assert best_common == 268
print("Smallest added-point denominator: 67; smallest full common denominator: 268")
