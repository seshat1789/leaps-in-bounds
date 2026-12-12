# Solving the bottom chain

The numbers refer to the [labeled diagram](contacts.md). Take the minimum
separation of centers to be one. Use the horizontal base from $(0,0)$ to
$(L,0)$, so the center triangle is

$$0\le y,\qquad y/\sqrt3\le x\le L-y/\sqrt3.$$

Write $L=2c$, $a=c-2$ and $H=\sqrt3 a$. This calculation derives a
packing and establishes uniqueness within the specified contact pattern
and wall order. The [rigidity argument](rigidity.md) explains why that
pattern forces the frame to be symmetric.

## The frame

The four complete rows down from the apex form a triangular lattice.
The fifth row has sites 14, 16 and 21 at $(a,H),(c,H),(a+4,H)$.
For $j=1,2,3,4$ the full row just $j$ steps above it consists of

$$(a+j/2+i,\ H+j\sqrt3/2),\qquad i=0,\ldots,4-j.$$

In order of increasing height the labels are (18, 19, 7, 13), (4, 8, 11),
(15, 6), and (17). Corners 22 and 12 are the base endpoints. Site 20 is
one unit below site 16, at $(c,H-1)$. Thus $a\ge1/\sqrt3$.
Site 2 touches sites 22 and 14, whose separation is $2a$, so $a\le1$.

Put $b=\sqrt{1-a^2}$. Of the two unit-circle intersections about 22 and
14, only the one on the inward side of the left wall can be used. Thus
site 2 has coordinates

$$u=(a+\sqrt3 b)/2,\qquad v=(\sqrt3 a-b)/2.$$

Since the base meets the unit circle about 2 at the origin and at site 9,
the latter has coordinates $(2u,0)$. Its unit contact with 20 gives

$$(c-2u)^2+(H-1)^2=1.$$

Substitute $c-2u=2-\sqrt3 b$ and use $a^2+b^2=1$ to get

$$a+2b=7/(2\sqrt3).$$

The left side decreases strictly on $[1/\sqrt3,1]$ because $b<2a$.
The two endpoint values straddle the right side. Direct substitution
gives the unique solution

$$a=\frac{7+2\sqrt{11}}{10\sqrt3},\qquad b=\frac{14-\sqrt{11}}{10\sqrt3}.$$

Reflect 2 and 9 in $x=c$ to obtain 1 and 10. This accounts for all
twenty frame sites.

## Two loose sites

Place site 3 at $(a+1,H-1/4)$ and site 5 at $(a+3,H-1/4)$.
The following rational inequalities follow by squaring the positive
radicals in the coordinate formulas.

| Quantity | Strict lower bound | Strict upper bound |
| --- | ---: | ---: |
| $a$ | 0.78 | 0.80 |
| $b$ | 0.60 | 0.63 |
| $H$ | 1.35 | 1.39 |
| $u$ | 0.90 | 0.95 |
| $v$ | 0.36 | 0.40 |
| $c-2u=2-\sqrt3 b$ | 0.90 | 0.97 |

**Walls.** The extreme sites of each complete lattice row lie on the two
sloping edges, as do sites 14 and 21. The four base sites lie on the base
segment. The displayed bounds put 2, 20 and 1 strictly inside all walls.
Each loose site moves one unit inwards horizontally from the nearer
fifth-row wall site and down by a quarter.

**Distances within the frame.** All rows at or above $H$ lie on a
triangular lattice of minimum separation one. The bottom chain, from
left to right, is 22, 2, 9, 20, 10, 1, 12. Consecutive sites have distance
one. Each successive horizontal gap is either $u$ or $c-2u$, so
nonconsecutive sites are more than 1.8 apart horizontally. Each base
site is over one below the fifth row. Each of 2, 20 and 1 touches the
corresponding fifth-row site 14, 16 or 21. The other fifth-row sites are
over one away horizontally. The higher rows are over one above the
entire bottom chain.

**Clearance of the loose sites.** By symmetry it suffices to check 3.
It is over one vertically from each base site and each row above $H$.
Its horizontal offsets from 14, 16 and 21 are 1, 1 and 3, with nonzero
vertical offset. Its offset from 20 is one horizontally and $3/4$
vertically. Site 2 is over 0.83 away horizontally and over 0.70
vertically, giving squared distance above one. Site 1 is over one away
horizontally and site 5 is two away. Thus there is room to move each
loose site independently. See the [complete cage analysis](cages.md).

## Unit-radius disks

Doubling these coordinates and translating by $(\sqrt3,1)$ gives a unit
of clearance on each side of the outer triangle. Its side length is

$$2L+2\sqrt3=8+\frac{44\sqrt3+4\sqrt{33}}{15}.$$
