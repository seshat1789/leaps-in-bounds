"""Count free Perles extension points using exact secant incidences (Python 3)."""
from collections import Counter
from itertools import combinations
from typing import NamedTuple


class Quad(NamedTuple):
    """The integer a + b*t, where t^2 = t+1."""
    a: int
    b: int = 0

    def __add__(self, other):
        return Quad(self.a + other.a, self.b + other.b)

    def __sub__(self, other):
        return Quad(self.a - other.a, self.b - other.b)

    def __mul__(self, other):
        return Quad(self.a * other.a + self.b * other.b,
                    self.a * other.b + self.b * other.a + self.b * other.b)

    def norm(self):
        return self.a**2 + self.a*self.b - self.b**2


ZERO = Quad(0)
ONE = Quad(1)
T = Quad(0, 1)
POINTS = [(ONE, ZERO, ZERO), (ZERO, ONE, ZERO), (ONE, T, ZERO),
          (T, ONE, ZERO), (ZERO, ZERO, ONE), (ONE, ZERO, ONE),
          (ZERO, ONE, ONE), (ONE, T, ONE), (T, ONE, ONE)]


def cross(u, v):
    return tuple(u[(i+1) % 3]*v[(i+2) % 3] - u[(i+2) % 3]*v[(i+1) % 3]
                 for i in range(3))


def det(u, v, w):
    a, b, c = cross(u, v)
    return a*w[0] + b*w[1] + c*w[2]


def prime_divisors(n):
    n = abs(n)
    divisors = set()
    k = 2
    while k*k <= n:
        while n % k == 0:
            divisors.add(k)
            n //= k
        k += 1
    if n > 1:
        divisors.add(n)
    return divisors


def secants():
    lines = {}
    for u, v in combinations(POINTS, 2):
        brackets = [det(u, v, w) for w in POINTS]
        assert all(b.norm() in (-1, 0, 1) for b in brackets)
        on_line = tuple(i for i, b in enumerate(brackets) if b == ZERO)
        lines.setdefault(on_line, cross(u, v))
    assert len(lines) == 15
    return list(lines.values())


def intersections(lines, minors, vanishes):
    """Group pairs of lines by their common intersection, using triple concurrence."""
    groups = set()
    for i, j in combinations(range(len(lines)), 2):
        through = {i, j}
        for k in range(len(lines)):
            if k not in (i, j) and vanishes(minors[tuple(sorted((i, j, k)))]):
                through.add(k)
        groups.add(frozenset(through))
    sizes = Counter(map(len, groups))
    assert sum(n*m*(m-1)//2 for m, n in sizes.items()) == 105
    return dict(sorted(sizes.items()))


def constant(sizes):
    # q^2 + q + 1 - 15(q+1) + sum_X (multiplicity(X)-1).
    return -14 + sum(n*(m-1) for m, n in sizes.items())


def cases():
    lines = secants()
    minors = {ids: det(*(lines[i] for i in ids))
              for ids in combinations(range(len(lines)), 3)}
    assert len(minors) == 455
    generic = intersections(lines, minors, lambda b: b == ZERO)
    print("generic", generic, "constant", constant(generic))
    exceptional = sorted({p for b in minors.values() if b != ZERO
                          for p in prime_divisors(b.norm())})
    print("prime divisors of nonzero concurrence norms", exceptional)
    result = {}
    for p in exceptional:
        roots = [r for r in range(p) if (r*r - r - 1) % p == 0]
        for r in roots or [None]:
            if r is None:
                # The quadratic is irreducible in F_p. Either root generates F_(p^2).
                def vanishes(b):
                    return b.a % p == b.b % p == 0
            else:
                def vanishes(b):
                    return (b.a + r*b.b) % p == 0
            sizes = intersections(lines, minors, vanishes)
            result[p, r] = sizes
            print("p", p, "root", r, "multiplicities", sizes, "constant", constant(sizes))
    return generic, result


def direct_count(p, root):
    """Test every affine position against all 36 original pairs in a small field."""
    if root is None:
        values = [Quad(a, b) for a in range(p) for b in range(p)]
        def zero(v):
            return v.a % p == v.b % p == 0
    else:
        values = [Quad(a) for a in range(p)]
        def zero(v):
            return (v.a + root*v.b) % p == 0
    pairs = list(combinations(POINTS, 2))
    return sum(all(not zero(det(u, v, (x, y, ONE))) for u, v in pairs)
               for x in values for y in values)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O so the certificate checks are enabled.")
    generic, exceptional = cases()
    assert generic == {2: 32, 3: 1, 4: 5, 5: 4}
    assert exceptional == {(2, None): {2: 2, 3: 9, 4: 6, 5: 4},
                           (5, 3): {2: 14, 3: 7, 4: 5, 5: 4}}
    for p, r, q in [(2, None, 4), (5, 3, 5), (3, None, 9), (11, 4, 11),
                    (11, 8, 11)]:
        actual = direct_count(p, r)
        assert actual == q*q - 14*q + constant(exceptional.get((p, r), generic))
        print("direct count at q", q, "root", r, "=", actual)
