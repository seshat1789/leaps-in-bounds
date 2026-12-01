"""Exact projective operations for FMM matrix 456390 in Q(sqrt(5))."""
from math import gcd

SIGNS = b"0000++++++++++++0++++++++++0--+----++++++++0-+0---+++0+++++++++++0++0--0+++++-++++++"
# Each pair represents a+b*sqrt(5). All coordinates are twice the archive entries.
ROWS = [
    [(-2,0),(2,0),(2,0),(2,0),(2,0),(0,0),(0,0),(-2,0),(-2,0)],
    [(2,0),(0,0),(-3,1),(1,-1),(0,0),(2,0),(0,0),(-1,1),(2,0)],
    [(0,0),(-4,0),(2,-2),(-6,2),(0,0),(0,0),(2,0),(4,0),(-2,2)],
]


def multiply(x, y):
    a, b = x
    c, d = y
    return a*c + 5*b*d, a*d + b*c


def difference(x, y):
    return x[0] - y[0], x[1] - y[1]


def raw_cross(u, v):
    a, b, c = u
    x, y, z = v
    return (difference(multiply(b,z), multiply(c,y)),
            difference(multiply(c,x), multiply(a,z)),
            difference(multiply(a,y), multiply(b,x)))


def normalized_cross(u, v):
    coords = raw_cross(u, v)
    a, b = next(p for p in coords if p != (0, 0))
    scaled = [multiply(p, (a, -b)) for p in coords]
    divisor = gcd(*(j for pair in scaled for j in pair))
    if a*a < 5*b*b:
        divisor = -divisor
    return tuple((x//divisor, y//divisor) for x, y in scaled)


def determinant_sign(u, v, w):
    products = [multiply(p, q) for p, q in zip(raw_cross(u, v), w)]
    a, b = map(sum, zip(*products))
    if a*b >= 0:
        return (a+b > 0) - (a+b < 0)
    return ((a > 0) - (a < 0)) * ((a*a > 5*b*b) - (a*a < 5*b*b))
