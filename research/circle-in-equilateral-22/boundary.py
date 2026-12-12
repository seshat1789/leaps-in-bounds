"""Exact boundary and coverage checks for the fixed 20-site t22a frame.

Run: python boundary.py

All coordinates lie in Q(sqrt(3),sqrt(11)). For each closed arc and each
frame site, the separation test is a quadratic on a closed parameter interval.
The test uses endpoints and any interior minimum, never a mesh of samples.
The board-exhaustion argument and the extension from arcs to their interior
are described beside the finite checks that support them. This is an audit
of one fixed frame, not an optimality or rigidity test for arbitrary frames.
"""

from dataclasses import dataclass
from fractions import Fraction
from functools import total_ordering
from itertools import combinations
from math import isqrt


def check(condition, message):
    if not condition:
        raise ValueError(message)


@total_ordering
@dataclass(frozen=True, eq=False)
class K:
    """Coefficients of 1, sqrt(3), sqrt(11), sqrt(33), in that order."""
    coeff: tuple

    @staticmethod
    def scalar(n):
        if isinstance(n, K):
            return n
        return K((Fraction(n), 0, 0, 0))

    def __add__(self, other):
        return K(tuple(a+b for a, b in zip(self.coeff, K.scalar(other).coeff)))

    __radd__ = __add__

    def __neg__(self):
        return K(tuple(-a for a in self.coeff))

    def __sub__(self, other):
        return self + (-K.scalar(other))

    def __rsub__(self, other):
        return K.scalar(other) - self

    def __mul__(self, other):
        out = [0]*4
        for i, a in enumerate(self.coeff):
            for j, b in enumerate(K.scalar(other).coeff):
                out[i ^ j] += a*b*(1, 3, 11, 33)[i & j]
        return K(tuple(out))

    __rmul__ = __mul__

    def conjugate(self, bit):
        return K(tuple(-a if i & bit else a for i, a in enumerate(self.coeff)))

    def __truediv__(self, other):
        z = K.scalar(other)
        numerator = z.conjugate(2)
        partial_norm = z*numerator
        numerator *= partial_norm.conjugate(1)
        denominator = (z*numerator).coeff
        check(denominator[1:] == (0, 0, 0) and denominator[0] != 0,
              "field division by zero or invalid norm")
        return self*numerator*Fraction(1, denominator[0])

    def __eq__(self, other):
        if not isinstance(other, (int, Fraction, K)):
            return NotImplemented
        return self.coeff == K.scalar(other).coeff

    def __lt__(self, other):
        diff = self-K.scalar(other)
        if diff == 0:
            return False
        # 3 and 11 are independent square classes, hence the four basis
        # elements are independent. For a nonzero element these certified
        # rational enclosures eventually exclude zero.
        scale = 1 << 20
        while True:
            lo = hi = diff.coeff[0]*scale
            for a, n in zip(diff.coeff[1:], (3, 11, 33)):
                root = isqrt(n*scale*scale)
                lo += min(a*root, a*(root+1))
                hi += max(a*root, a*(root+1))
            if hi < 0:
                return True
            if lo > 0:
                return False
            scale *= scale


Z = K.scalar(0)
ONE = K.scalar(1)
R3 = K((0, 1, 0, 0))
R11 = K((0, 0, 1, 0))
half = Fraction(1, 2)


def dot(p, q):
    return p[0]*q[0] + p[1]*q[1]


def minus(p, q):
    return p[0]-q[0], p[1]-q[1]


def dist2(p, q):
    d = minus(p, q)
    return dot(d, d)


def reflect(p):
    return 4-p[0], p[1]


def between(value, lo, hi, name):
    check(Fraction(lo) < value < Fraction(hi), f"{name} outside ({lo}, {hi})")


def frame():
    a = (7 + 2*R11)/(10*R3)
    b = (14 - R11)/(10*R3)
    H = R3*a
    k = R3*b
    u, v = (a+k)/2, (H-b)/2
    check(a*a+b*b == 1 and 2*R3*(a+2*b) == 7, "unsquared frame equations")
    check(k == 2*u-a and (2-k)*(2-k)+(H-1)*(H-1) == 1, "chain closure")
    check(4+2*a == 4+(7+2*R11)/(5*R3), "center-board side")
    for label, x, lo, hi in (("a", a, ".78", ".80"), ("b", b, ".60", ".63"),
                             ("H", H, "1.35", "1.39"), ("u", u, ".90", ".95"),
                             ("v", v, ".36", ".40"), ("k", k, "1.03", "1.10"),
                             ("2-k", 2-k, ".90", ".97")):
        between(x, lo, hi, label)
    sites = {14: (Z, H), 16: (2*ONE, H), 21: (4*ONE, H), 22: (-a, Z),
             2: (u-a, v), 9: (k, Z), 20: (2*ONE, H-1)}
    for left, right in ((22, 12), (2, 1), (9, 10)):
        sites[right] = reflect(sites[left])
    rows = ((18, 19, 7, 13), (4, 8, 11), (15, 6), (17,))
    for j, row in enumerate(rows, 1):
        for i, label in enumerate(row):
            sites[label] = ONE*(j*half+i), H+j*R3/2
    check(len(sites) == 20, "frame cardinality")
    for label, (x, y) in sites.items():
        check(y >= 0 and R3*(x+a) >= y and R3*(4+a-x) >= y, f"wall at {label}")
    for i, j in combinations(sites, 2):
        check(dist2(sites[i], sites[j]) >= 1, f"frame overlap {i},{j}")
    mirror = {}
    for i, p in sites.items():
        hits = [j for j, q in sites.items() if q == reflect(p)]
        check(len(hits) == 1, f"reflected label {i}")
        mirror[i] = hits[0]
    return a, b, H, k, u, v, sites, rows, mirror


def check_cover(a, H, sites, rows):
    # In each slab above the lowest complete upper row, horizontal sections
    # of the following unit triangles tile the board section. Each boundary
    # is affine in height. Ordered section endpoints at BOTH slab heights,
    # including repetitions for collapsed triangles, prove the tiling for
    # the whole slab by linear interpolation. In a unit triangle a barycentric
    # weight is >=1/3; the triangle inequality gives distance <=2/3 to
    # that vertex. This excludes every point, including triangle edges.
    for row in rows:
        p, q = sites[row[0]], sites[row[-1]]
        check(p[1] == R3*(p[0]+a) and q[1] == R3*(4+a-q[0]), "row endpoints on walls")
    for lower, upper in zip(rows, rows[1:]):
        spans = []
        for j, top in enumerate(upper):
            spans.append((lower[j], lower[j+1], top, top))
            if j+1 < len(upper):
                spans.append((lower[j+1], lower[j+1], top, upper[j+1]))
        for l, r, L, R in spans:
            vertices = {l, r, L, R}
            check(len(vertices) == 3 and all(dist2(sites[i], sites[j]) == 1
                  for i, j in combinations(vertices, 2)), "nonunit tiling triangle")
            check(sites[l][0] <= sites[r][0] and sites[L][0] <= sites[R][0], "reversed section")
        check(spans[0][::2] == (lower[0], upper[0]) and
              spans[-1][1::2] == (lower[-1], upper[-1]), "slab start/end")
        for s, t in zip(spans, spans[1:]):
            check(s[1] == t[0] and s[3] == t[2], "gap between triangle sections")

    # From H to the lowest complete upper row the board is inside [0,4].
    # Half-unit endpoint gaps and unit spacing bound the horizontal distance.
    # Vertical distance is at most sqrt(3)/2, strictly less above H.
    xs = [sites[i][0] for i in rows[0]]
    check(xs == [half, 3*half, 5*half, 7*half] and half*half+R3*R3/4 == 1,
          "upper strip coverage")
    check(all((ONE*i, H) in sites.values() for i in (0, 2, 4)), "even sites on H")

    chain = [sites[i] for i in (22, 2, 9, 20, 10, 1, 12)]
    check(chain[0][0] == -a and chain[-1][0] == 4+a, "coverage of base endpoints")
    for p, q in zip(chain, chain[1:]):
        check(0 < q[0]-p[0] <= 1 and dist2(p, q) == 1, "bottom chain order/contact")
    check(all(0 <= y <= Fraction(".40") for x, y in chain), "bottom chain height")
    check(half*half+Fraction(".85")**2 < 1, "base strip strict coverage")
    # In the intermediate strip the vertical difference from y=H is <.54.
    # Both absolute horizontal differences from 0 and 2 must exceed .84.
    # Combine this with x>=-a>-.80 and x<=2 on the reflected half-board.
    check(H-Fraction(".85") < Fraction(".54") and
          Fraction(".84")**2+Fraction(".54")**2 < 1 and a < Fraction(".80"),
          "middle strip exclusion")


def check_envelope(a, b, H, k, u, v, sites, corners):
    P, T, V = (corners[n] for n in ("P", "T", "V"))
    lo, hi = Fraction(".84"), Fraction("1.16")
    check(lo < u < 1 < k < hi, "abscissa order")
    # Positive bottom ordinate and upper branch BELOW H: these signs select
    # the exact circle-square-root branches, with no squaring ambiguity.
    check(Fraction(".95") < P[1] < 1 < H and V == (k, ONE) and T == (ONE, H), "ordinates")
    for cx in (lo, hi):
        dx = cx-k
        check(-Fraction(".26") < dx < Fraction(".26") and
              1-dx*dx > Fraction(".96")**2, "lower branch at exterior endpoint")
        t = min(cx, 2-cx)
        check(1-t*t > (H-Fraction(".85"))*(H-Fraction(".85")), "upper branch at exterior endpoint")
    check(1-(1-k)*(1-k) < H*H, "strict vertical gap at central abscissa")
    # Two distinct equal-radius circles have at most two intersections:
    # subtract their equations to get a nonconstant line, then a quadratic.
    # The second intersection is exhibited for each relevant pair. Thus the
    # continuous vertical gap cannot change sign again on either half.
    for i, j, p, q in ((9, 14, P, sites[2]), (9, 16, V, sites[20])):
        check(i != j and sites[i] != sites[j] and p != q, "degenerate intersection")
        for vtx in (p, q):
            check(dist2(vtx, sites[i]) == dist2(vtx, sites[j]) == 1, "circle intersection")
        check(not lo <= q[0] <= hi and
              all(p[d]+q[d] == sites[i][d]+sites[j][d] for d in (0, 1)),
              "extraneous intersection")
    # Lower ordinate increases with x<=k; upper ordinate never exceeds H.
    # The rectangular enclosure is strictly inside the board.
    check(P[1] > 0 and u > 0 and R3*(u+a) > H and k < 2, "strict board clearance")
    check(minus(P, sites[2]) == (a, b) and a > 0 and b > 0, "site 2 clearance at P")
    check(2-k > Fraction(".90") and 1-v > Fraction(".60") and
          Fraction(".90")**2 + Fraction(".60")**2 > 1, "site 20 clearance")
    for i in (22, 10, 1, 12, 21):
        x = sites[i][0]
        check(x < u-1 or x > k+1, f"horizontal clearance of {i}")
    check(all(sites[i][0] >= 4-k for i in (10, 1, 12)), "reflected bottom-chain order")
    # On [u,k], e=|x−1| is <1/2, so the closest fourth-row abscissa is
    # horizontal distance 1/2−e. Write z=sqrt(2e−e²). Expanding
    # (1/2−e)²+(sqrt(3)/2+z)²−(1+e+sqrt(3)*z) gives the coefficients
    # below for 1,e,e²,z,z². They equal those of z²−2e+e², identically zero
    # on the branch. Hence the lower bound is strict for e>0 and equality
    # on the upper envelope requires x=1 and y=H.
    check(1-u < half and k-1 < half, "nearest fourth-row abscissa")
    coeff = (half*half+R3*R3/4-1, -2*half-1, 1, 2*(R3/2)-R3, 1)
    check(coeff == (0, -2, 1, 0, 1), "fourth-row clearance identity")
    check(all(sites[i][1]-H > 1 for i in (4, 8, 11, 15, 6, 17)), "upper row clearance")
    check(k-u < Fraction(".20") and v < Fraction(".40") and
          Fraction(".20")**2+Fraction(".40")**2 < 1 and 4-2*k > Fraction("1.80"),
          "component diameter and separation")
    check(all(not (u <= x <= k and P[1] <= y <= H) for x, y in sites.values()),
          "frame center inside cage rectangle")


def vertex_contacts(p, sites):
    result = []
    for i, q in sorted(sites.items()):
        gap = dist2(p, q)-1
        check(gap >= 0, f"vertex inside disk {i}")
        if gap == 0:
            result.append(i)
    return tuple(result)


def arc_contacts(label, start, end, axis, lateral, sites):
    # Relative to this orthonormal basis the unit arc is
    # ((1-t²)/(1+t²), 2t/(1+t²)). Its inverse is t=lateral/(1+axis).
    # Both endpoints lie in the front hemisphere, and throughout this chart
    # the lateral component increases strictly on (-1,1). The three chosen
    # bases select the lower, lower, and upper branches of circles 14,16,9.
    center = sites[label]
    check(dot(axis, axis) == dot(lateral, lateral) == 1 and dot(axis, lateral) == 0,
          "arc basis")
    def parameter(p):
        delta = minus(p, center)
        front, side = dot(delta, axis), dot(delta, lateral)
        check(dot(delta, delta) == 1 and front > 0, "invalid arc endpoint")
        return side/(1+front)
    lo, hi = sorted((parameter(start), parameter(end)))
    check(-1 < lo < hi <= 0, "wrong parameter branch")
    contacts = []
    for i, site in sorted(sites.items()):
        delta = minus(center, site)
        length = dot(delta, delta)
        along = 2*dot(delta, axis)
        A, B, C = length-along, 4*dot(delta, lateral), length+along
        # Q(t) = (1+t²) (distance²−1). An interior zero of a nonnegative,
        # nonconstant quadratic must be a strict interior minimum.
        def poly(t):
            return (A*t+B)*t+C
        check(poly(lo) >= 0 and poly(hi) >= 0, f"negative arc endpoint at site {i}")
        if A == B == C == 0:
            contacts.append(i)
        elif A > 0:
            minimum = -B/(2*A)
            if lo < minimum < hi:
                check(poly(minimum) > 0, f"overlap or isolated interior contact at site {i}")
    return tuple(contacts)


def main():
    a, b, H, k, u, v, sites, rows, mirror = frame()
    corners = {"P": (u, H-v), "T": (ONE, H), "V": (k, ONE)}
    check_cover(a, H, sites, rows)
    check_envelope(a, b, H, k, u, v, sites, corners)
    signatures = {name: vertex_contacts(p, sites) for name, p in corners.items()}
    for arc, label, axis, lateral in (
        ("PT", 14, (1, 0), (0, 1)), ("TV", 16, (-1, 0), (0, 1)),
        ("PV", 9, (0, 1), (1, 0)),
    ):
        signatures[arc] = arc_contacts(label, corners[arc[0]], corners[arc[1]],
                                       axis, lateral, sites)
    # Each circle stays clear on the boundary. Since its center is outside the
    # bounding rectangle, squared distance has no stationary point in the open
    # region. Thus its minimum on the compact filled region is on the boundary,
    # and no additional contact or overlap is possible in the open interior.
    signatures["interior"] = ()
    for name, signature in signatures.items():
        opposite = tuple(sorted(mirror[i] for i in signature))
        print(f"{name:8} left={signature} right={opposite}")
    print("Fixed-frame board exhaustion, arc clearance and component separation passed.")


if __name__ == "__main__":
    main()
