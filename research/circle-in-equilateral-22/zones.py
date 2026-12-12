"""Six-grid labels and a sufficient Cartesian local-leaf test for t22a.

Run python -B zones.py for the labeled masks and exact nearest-integer
reference triples. Uses only frame.Interval and rational operations.
The physical board here is the triangle of centers with its base midpoint
at (0,0), not the enlarged unit-disk container.

For board side L and its Cartesian coordinates (X,Y), the grid triple is
S/L times (2Y/sqrt(3), L/2+X-Y/sqrt(3), L/2-X-Y/sqrt(3)).
Hence if delta is the difference of two triples of sum S, then
    dX = L/(2S) * (delta[1]-delta[2]),
    dY = sqrt(3)*L/(2S) * delta[0].
The formulas compare points at the SAME side L. A packing on a smaller
board is first dilated to side L about its base midpoint, increasing
distances. Thus a normalized strict improvement inside a certified zone
is subject to the fixed-side local certificate.

The code tests a closed Cartesian radius 1/n using outward intervals.
Alternatively, if every grid coordinate is within e integer ticks of its
rounded reference, then max(|dX|,|dY|) <= L*(e+1/2)/S. Thus the exact
inequality n*L*(e+1/2) <= S suffices when using uniform boxes.

All six axis permutations are generated. There are three distinct masks:
reflection exchanges the two nonvertical coordinate axes and exchanges
left/right frame labels. No coordinate or label of either loose site is
required at a local leaf. For an occupancy with additional sites, verify
inclusion of the required 20 labels AND the boxes of those 20 sites for
one common orientation. Mask inclusion alone does not prove locality.
The label calculation at the exact reference does not assert that every
nearby arrangement receives that assignment, or establish global coverage.
"""
import json
from fractions import Fraction as F
from itertools import permutations

from frame import Interval as I


R = 65536
S = 6*R
CELLS = [(i,j,n-i-j) for n in (5,4) for i in range(n+1) for j in range(n+1-i)]
AXES = (0,1,2)
WALLS = ({22,9,10,12}, {17,15,4,18,14,22}, {17,6,11,13,21,12})
G = I(3).sqrt()
A = (7+2*I(11).sqrt()) * G * F(1,30)
B = (14-I(11).sqrt()) * G * F(1,30)
L = 4+2*A


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def divide(x,y):
    check(y.lo > 0, "positive divisor required")
    return x * I(1/y.hi,1/y.lo)


def reference():
    """Canonical oriented triples in grid ticks, rigorously enclosed."""
    h, H, c = G*F(1,2), G*A, L*F(1,2)
    u, v = (A+G*B)*F(1,2), (H-B)*F(1,2)
    sites = {}
    for level, ids in enumerate(((17,), (15,6), (4,8,11), (18,19,7,13))):
        for j,i in enumerate(ids):
            sites[i] = (I(j-F(level,2)), (L-level)*h)
    sites.update({14:(I(-2),H),16:(I(0),H),21:(I(2),H),
                  22:(-c,I(0)),12:(c,I(0)),2:(u-c,v),1:(c-u,v),
                  9:(2*u-c,I(0)),10:(c-2*u,I(0)),20:(I(0),H-1)})
    result = {}
    for site,(x,y) in sites.items():
        height = divide(y,G)
        triple = [divide(S*t,L) for t in (2*height,c+x-height,c-x-height)]
        wall = [site in labels for labels in WALLS]
        for k,t in enumerate(triple):
            # Row endpoints lie on the two straight sloping edges; the
            # four specified base sites have zero height by construction.
            if wall[k] or sum(wall) == 2:
                n = 0 if wall[k] else S
                check(t.lo <= n <= t.hi, ("inconsistent wall",site,k))
                triple[k] = I(n)
            else:
                check(0 < t.lo <= t.hi < S, ("unexpected boundary",site,k))
        result[site] = tuple(triple)
    return result


def assign(triple):
    # Test all cells that could intersect the interval enclosure, not
    # only cells that contain the entire box. This excludes ambiguous
    # closed-cell assignments, including cells touched at a single face.
    possible = [j for j,c in enumerate(CELLS)
                if all(t.hi >= R*k and t.lo <= R*(k+1) for t,k in zip(triple,c))]
    check(len(possible) == 1, ("ambiguous cell",possible))
    j = possible[0]
    check(all(R*k <= t.lo <= t.hi <= R*(k+1) for t,k in zip(triple,CELLS[j])),
          "uncertified containment")
    return j


def nearest(x):
    n = round(x.lo)
    check(n-F(1,2) < x.lo <= x.hi < n+F(1,2), "ambiguous nearest integer")
    return n


def templates():
    ref = reference()
    for perm in permutations(AXES):
        result = {}
        for site, xyz in ref.items():
            oriented = tuple(xyz[k] for k in perm)
            cell = assign(oriented)
            check(cell not in result, ("duplicate cell",site,cell))
            result[cell] = (site,oriented)
        yield perm,result


def zone_fits(boxes, perm, template, n):
    """boxes[cell] = [lo0,lo1,lo2,hi0,hi1,hi2], in the permuted grid.

    The caller supplies n from a verified fixed-side Cartesian radius
    certificate and must separately establish that all indicated cells
    are occupied and their points satisfy these boxes.
    """
    check(type(n) is int and n > 0, "invalid reciprocal radius")
    check(sorted(perm) == list(AXES) and len(template) == 20, "invalid template")
    inv = [perm.index(k) for k in AXES]
    for cell,(_,ref) in template.items():
        if cell not in boxes:
            return False
        b = boxes[cell]
        check(len(b) == 6 and all(type(v) is int for v in b), "invalid box")
        # Return inconclusive for inconsistent endpoints; a local proof
        # need not rely on emptiness.
        if any(b[k] > b[k+3] for k in AXES):
            return False
        d = [I(b[k],b[k+3])-ref[k] for k in inv]
        for scaled in (n*L*(d[1]-d[2]), n*G*L*d[0]):
            if scaled.lo < -2*S or scaled.hi > 2*S:
                return False
    return True


def summary():
    out = []
    for perm,table in templates():
        out.append(dict(permutation=perm, mask=sum(1<<i for i in table),
                        sites={site:[cell,*map(nearest,q)] for cell,(site,q) in table.items()}))
    check(len({t["mask"] for t in out}) == 3, "unexpected symmetry count")
    return dict(S=S, R=R, site_record="cell, rounded q0, rounded q1, rounded q2",
                orientations=out)


if __name__ == "__main__":
    print(json.dumps(summary(),sort_keys=True))
