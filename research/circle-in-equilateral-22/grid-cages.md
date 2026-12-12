# The closed t22a cages stay inside their six-grid cells

For the canonical oriented frame, every feasible left loose site belongs
strictly inside cell 7, with label (1,1,3). Every feasible right loose
site belongs strictly inside cell 9, with label (1,3,1). This includes
all three circular arcs and their vertices. No equality placement for
this fixed frame admits a second cell assignment.

Use the coordinates of [cages.md](cages.md). In physical units the
sum-plane triple for the left cage is

    A = 2y/√3,   B = a + ξ − y/√3,   C = 4 + a − ξ − y/√3.

Here A+B+C=L. The closed cage satisfies u ≤ ξ ≤ k and H−v ≤ y ≤ H,
where H=√3 a. The bounds in [derivation.md](derivation.md) imply
5.56 < L < 5.60, 0.78 < a < 0.80, 0.90 < u < 0.95,
1.03 < k < 1.10 and H−v > 0.95.

For B, bounding ξ and y independently would waste the small clearance
near the lower grid line. Instead, if ξ ≥ 1 then B ≥ ξ ≥ 1. If ξ ≤ 1,
the upper arc about site 14 gives

    B ≥ ξ + sqrt(1−ξ²)/√3 ≥ 1.

The last step follows by squaring: 1−ξ²−3(1−ξ)² = 2(1−ξ)(2ξ−1) ≥ 0.
The bound B=1 is attained at the top corner T of the cage.

Using √3 < 1.74 and the rectangle bounds gives

    1.09 < A < 1.60,    1 ≤ B < 1.36,    2.90 < C < 3.36.

For example C ≥ 4−ξ > 2.90 because y ≤ H; its upper bound uses
a < 0.80, ξ > 0.90 and y/√3 > 0.95/1.74. Multiplication by 6/L
puts the three coordinates strictly in (1,2), (1,2), (3,4),
respectively. In fact each is more than 0.07 grid spacings from every
integer. Reflection swaps B and C. Thus independent motion throughout
either closed cage leaves its grid label unchanged.

The [exact census](grid.md) leaves three possible full
masks among 360 frame-conditioned choices. Subtracting the corresponding
frame masks from [zones.py](zones.py) gives exactly the two extra bits
predicted by permuting these cage labels:

| Frame mask | Additional cell indices | Full mask |
|---:|---|---:|
| 46136691 | 7, 9 | 46137331 |
| 35437574015 | 7, 16 | 35437639679 |
| 38690143743 | 9, 16 | 38690209791 |

The cage bounds prove these assignments for the exact frame and its
triangle symmetries. The census assumes the specified occupied
cells. It leaves unrestricted global optimality open.
