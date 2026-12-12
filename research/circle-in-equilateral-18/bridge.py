"""Run python bridge.py beside the two published reconstruction modules.

Refine the published scalar bracket without assuming monotonicity. Convert
every scalar site to the oblique coordinates of the 31-variable system.
Containment puts at least one scalar closure root in the contraction ball.
At such a root the scalar construction satisfies all the contact system's
equations by its exact geometric identities. Uniqueness inside that ball
therefore identifies the solutions without using the global packing proof.
This local comparison does not count roots elsewhere in the initial bracket.
"""
import json
from fractions import Fraction

import construction as scalar
import contact_system as system


def sign_at(side):
    return scalar.direction(scalar.closure(scalar.I.lift(side)))


def coordinate_intervals(lo, hi):
    side = scalar.I(scalar.I.lift(lo).lo, scalar.I.lift(hi).hi)
    pts = scalar.build(side)
    sqrt3 = scalar.I.lift(3).sqrt()
    result = []
    for label in system.FREE:
        x, y = pts[label]
        v = y / sqrt3
        # The oblique-to-Cartesian map is (u,v) -> (u/2+v,sqrt(3)*u/2).
        result.extend(((f"{label}.u", 2*v), (f"{label}.v", x-v)))
    result.append(("side", side))
    return [(label, Fraction(i.lo,scalar.DEN), Fraction(i.hi,scalar.DEN))
            for label,i in result]


def verify():
    core = scalar.verify(R=system.R, scale=system.K)
    scalar.require({(i,j) for i,j,_ in core["contacts"]} == set(system.CONTACTS),
                   "contact equations differ")
    scalar.require(all(t in core["wall_axes"][i] for i,t in system.WALLS),
                   "a prescribed wall is missing")
    scalar.require(system.FREE == sorted(set(range(1,19))-{3,5,6}) and
                   system.N == len(system.CONTACTS)+len(system.WALLS) == 31,
                   "unexpected variable or equation convention")

    center = system.enclosure()  # also certifies the self-map and contraction
    lo, hi = map(Fraction,core["center_triangle_side_interval"])
    left = sign_at(lo)
    scalar.require(left == -sign_at(hi), "initial bracket lacks opposite signs")
    for steps in range(97):
        boxes = coordinate_intervals(lo,hi)
        scalar.require(len(boxes)==len(center)==31,"coordinate count")
        radii = [max(abs(l-c),abs(h-c)) for (_,l,h),c in zip(boxes,center)]
        worst = max(range(31),key=radii.__getitem__)
        receipt = dict(side_bracket=[str(lo),str(hi)],additional_bisections=steps,
                       coordinates=len(boxes),ball_radius=str(system.DELTA),
                       largest_coordinate_deviation_bound=str(radii[worst]),
                       limiting_coordinate=boxes[worst][0])
        if radii[worst] <= system.DELTA:
            return dict(receipt,status="contained",
                        certified_margin=str(system.DELTA-radii[worst]))
        for (label,l,h),c in zip(boxes,center):
            if h<c-system.DELTA or l>c+system.DELTA:
                return dict(receipt,status="disjoint",separating_coordinate=label,
                            scalar_interval=[str(l),str(h)],ball_center=str(c))
        if steps==96:
            return dict(receipt,status="unresolved",reason="refinement limit")
        mid = (lo+hi)/2
        value = scalar.closure(scalar.I.lift(mid))
        if value.lo<=0<=value.hi:
            return dict(receipt,status="unresolved",reason="midpoint sign not isolated")
        if scalar.direction(value)==left:
            lo=mid
        else:
            hi=mid


if __name__=="__main__":
    result=verify()
    print(json.dumps(result,indent=2,sort_keys=True))
    raise SystemExit(0 if result["status"]=="contained" else 1)
