"""Verify isolation of each deleted middle center with integer arithmetic."""
from fractions import Fraction
from functools import reduce
from hashlib import sha256
from itertools import combinations
import json
from math import gcd
from pathlib import Path

here = Path(__file__).resolve().parent
raw = (here.parent / "1154.txt").read_bytes()
assert sha256(raw).hexdigest() == "e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41"
points = [tuple(map(int, row.split())) for row in raw.splitlines()]
core = [p for p in points if 38 not in map(abs, p[:12])]
core_set = set(core)
middle = [p for p in core if abs(p[12]) == 22]
assert len(core_set) == 1106 and len(middle) == 288
certificates = json.loads((here / "certificates.json").read_text())
symmetries = json.loads((here / "symmetries.json").read_text())
weights = json.loads((here.parent / "nine_covers.json").read_text())
dims = range(12)


def inner(first, second):
    return sum(a*b for a, b in zip(first, second, strict=True))


def linear_slacks(p):
    signs = tuple(1 if a > 0 else -1 for a in p)
    assert tuple([0]*12 + [44*signs[12]]) in core_set
    for subset in combinations(dims, 9):
        sums = [Fraction(0)]*12
        mask = sum(1 << i for i in subset)
        for block, numerator, denominator in weights[str(mask)]:
            assert numerator > 0 and denominator > 0 and block.bit_count() == 4
            q = tuple(22*signs[i] if block & (1 << i) else 0 for i in dims) + (0,)
            assert q in core_set and inner(q, p) == 968
            for i in dims:
                if block & (1 << i):
                    sums[i] += Fraction(numerator, denominator)
        assert sums == [int(i in subset) for i in dims]
    slacks = []
    for q in core:
        if inner(q, p) == 968:
            v = tuple(a*b for a, b in zip(signs, q, strict=True))
            coefficients = [4*v[12]] + [v[12]-2*v[i] for i in dims]
            scale = reduce(gcd, coefficients)
            slacks.append([c//scale for c in coefficients])
    return slacks


def bound_section(p, terms):
    slacks = linear_slacks(p)
    assert all(0 <= i < len(slacks) and 0 <= j < len(slacks) and isinstance(w,int) and w > 0
               for i,j,w in terms)
    scale = 10**9

    def polynomial(d):
        # 4 Q(d) = 4 sum d_i^2 + (4 + sum d_i)^2.
        original = 4*sum(x*x for x in d) + (4+sum(d))**2
        values = [inner(s, [1,*d]) for s in slacks]
        return scale*original + sum(w*values[i]*values[j] for i,j,w in terms)

    # Interpolate this degree-two polynomial at integer points. Bound each
    # nonconstant monomial by |d_i| <= 32, as proved from the nine-set covers.
    constant = polynomial([0]*12)
    upper = constant
    positive = []
    for i in dims:
        plus = [int(i == j) for j in dims]
        above = polynomial(plus)
        below = polynomial([-x for x in plus])
        assert (above - below) % 2 == 0
        linear = (above - below)//2
        square = above - constant - linear
        upper += 32*abs(linear) + 32**2*abs(square)
        positive.append(above)
    for i,j in combinations(dims, 2):
        mixed = polynomial([int(k in (i,j)) for k in dims]) - positive[i] - positive[j] + constant
        upper += 32**2*abs(mixed)
    return upper


representatives = []
bounds = []
for index, (reported, *terms) in certificates.items():
    p = middle[int(index)]
    upper = bound_section(p, terms)
    assert upper == reported and upper < 40*10**9
    representatives.append(p)
    bounds.append(upper)
covered = set()
for permutation, mask, height in symmetries:
    assert sorted(permutation) == list(dims) and 0 <= mask < 4096 and height in (0,1)
    def image(p):
        result = [0]*13
        for i,j in enumerate(permutation):
            result[j] = -p[i] if mask & (1 << j) else p[i]
        result[12] = -p[12] if height else p[12]
        return tuple(result)
    assert {image(q) for q in core} == core_set
    covered.update(image(q) for q in representatives)
assert covered == set(middle)
print(f"{len(representatives)} sections, {len(covered)} centers, Q <= {max(bounds)}/{4*10**9}")
