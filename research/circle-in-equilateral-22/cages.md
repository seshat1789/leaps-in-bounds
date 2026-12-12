# The two loose sites of the fixed t22a frame

Use the unit-separation coordinates and exact constants of
[derivation.md](derivation.md). Translate the horizontal origin to site 14,
writing ξ = x − a; keep y unchanged. Reflection in the board's median is
now ξ ↦ 4 − ξ. Set k = 2u − a = √3 b. The relevant frame sites are

| Site | (ξ,y) |
|---|---|
| 14, 16 | (0,H), (2,H) |
| 9, 20 | (k,0), (2,H−1) |
| 2 | (u−a,v) |
| 18, 19 | (1/2,H+√3/2), (3/2,H+√3/2) |

The full feasible set for **one** additional site has exactly two connected
components. One is the following closed three-arc region, the other its
reflection:

    u ≤ ξ ≤ k,
    sqrt(1 − (ξ−k)²) ≤ y ≤ H − sqrt(1 − min(ξ,2−ξ)²).

Its three corners are P = (u,H−v), T = (1,H), and V = (k,1). The upper
arcs PT and TV have centers 14 and 16; the lower arc PV has center 9.
In particular the inequalities include the vertices and arcs, where the
extra site may be tangent to the frame.

## Exhaustion of the board

Use reflection to restrict to ξ ≤ 2. Above the row at y = H+√3/2,
the unit equilateral lattice triangles cover the board, and each point
is strictly within one of some lattice vertex (for instance use a nearest
vertex of its triangle). In the strip from H to H+√3/2 the four sites
in that row have horizontal coordinates 1/2, 3/2, 5/2, 7/2. Every
point in the strip is horizontally within 1/2 of one of them. Thus only
y = H with integral ξ can survive there. The even choices are occupied;
the odd choices are T and its reflection.

At y ≤ 0.85, each point of the board is horizontally within 1/2 of a
bottom-chain site: the chain spans the full base and each consecutive
horizontal gap is at most one. These sites have heights between zero and
0.40, so the squared distance to one of them is at most
0.5²+0.85² < 1. This covers the base, including its corners.

For 0.85 < y ≤ H, use H < 1.39. Avoiding sites 14 and 16 requires
both |ξ| and |2−ξ| to exceed 0.84, since 0.84²+0.54² < 1.
The board gives ξ ≥ −a > −0.80, and we chose ξ ≤ 2, so only
0.84 < ξ < 1.16 remains. The board constants give
0.90 < u < 0.95 and 1.03 < k < 1.10. On this interval, avoidance
of sites 9, 14 and 16 gives exactly the two vertical bounds above, wherever
the upper bound is at least the lower one.

To find this horizontal range, split at ξ = 1. On the left the two
curves can meet only at an intersection of the unit circles about 9
and 14. Those circles already meet at site 2, and their second
intersection is its reflection in the midpoint of 9 and 14, namely P.
Site 2 lies outside the interval under consideration. The ordinates of
P select the stated branches, since 0 < H−v < H. On the right the two
circles are those about 9 and 16: their intersections are site 20 and
its reflection V. These pairs of intersections are distinct. At ξ=1 the
upper ordinate H exceeds the lower one. At ξ=0.84 and 1.16 the upper
ordinate is less than 0.85 while the lower one exceeds 0.96 (use
|ξ−k| < 0.26). Continuity now gives precisely [u,k], with a strict
vertical gap throughout its interior.

## No other frame site removes any part of the region

The lower ordinate increases from H−v to 1. Thus the region lies in
[u,k] × [H−v,H], where H−v > 0.95. At P the vector from site 2
is (a,H−2v) = (a,b), of length one. Both vector components are positive
and can only increase throughout the rectangle; equality occurs only
at P. Site 20 is strictly clear since the horizontal difference exceeds
0.90 and the vertical difference is at least 1−v > 0.60.
All the remaining bottom-chain sites other than 9 are already covered
by these comparisons or horizontally more than one away (site 22 is
at −a, and sites 10, 1, 12 lie at or beyond 4−k).

For the fourth row let e = |ξ−1|. The nearest horizontal difference
is 1/2−e. The upper bound on y gives a vertical difference of at least
√3/2 + sqrt(2e−e²). Their squared sum is

    1 + e + √3 sqrt(2e−e²) ≥ 1.

Equality occurs only at T, where the extra site touches both 18 and 19.
All higher rows are more than one above the region, and site 21 is
horizontally more than one away. The whole region lies strictly inside
the board: its height is positive, it is strictly to the right of
the left edge at height H, and it lies strictly left of the median.
This proves sufficiency as well as necessity.

Consequently P adds contacts with 2, 9, 14; T with 14, 16, 18, 19;
and V with 9, 16. The interiors of the three arcs have just their
defining contact. The two components have positive area and are
path-connected by their continuous vertical cross-sections.

## Two additional sites

Each component has diameter at most sqrt((k−u)²+v²)
< sqrt(0.20²+0.40²) < 1. Two sites cannot share a component, including
its boundary. Points from opposite components are separated horizontally
by at least 4−2k > 1.80. Thus the choices within the two components are
independent, including all boundary cases. For labeled sites there are
two components of the placement space, each a Cartesian product; for
unlabeled sites there is one product, parametrized by the left and
right positions. These conclusions concern this fixed frame only.
