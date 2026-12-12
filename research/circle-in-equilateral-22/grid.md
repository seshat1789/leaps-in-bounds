# A cell condition forcing the 22-point frame

Normalize the center triangle to side $L=4+(7+2\sqrt{11})/(5\sqrt3)$.
Measure distances in units of the required point separation. With the
horizontal base fixed, subdivide each edge into six equal intervals
and draw parallels to all three edges. There are 36 closed equilateral
cells of diameter $L/6<1$. A point on a shared edge may be assigned
to any one of its cells. No two points can have the same assignment.

**Claim.** Suppose 22 points in this triangle have mutual distances at
least one. If the assigned cells include the twenty cells in the table
below, the points in those cells are exactly the twenty frame sites of
[Graham and Lubachevsky's t22a](https://mathweb.ucsd.edu/~ronspubs/95_01_equilateral.pdf#page=8)
as realized in [the construction](derivation.md). The other two points
occupy the [two closed cages](cages.md), one in each, with either label
assignment and independent choices of position. The same
holds after a common symmetry of the board. No contacts or symmetry of
the packing are assumed.

| Cell numbers in the base orientation | Role |
|---|---|
| 0, 5, 20 | Three corner cells |
| 1, 4, 6, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 23, 25 | Other frame cells |
| 7, 9 | Forced remaining cells, a conclusion |

In particular a strictly smaller triangle cannot give such an assignment
after rescaling to $L$, since all distances would then exceed one. The
claim leaves open other cell sets. In the full problem with fixed corners
there are $\binom{33}{19}=818809200$ possible sets before geometric tests.
The 360 sets considered here are a specific class with no statistical
representativeness assumption.

## Corners

A sector here is the intersection of the closed board with the open unit
disk about a vertex, including the vertex and incident wall rays up to
radius one, exclusive. Each such sector contains at most one point of a
packing. For two radii $0\le r\le s<1$, their squared distance is at most
$r^2+s^2-rs\le s^2$, by the angle bound of 60 degrees. The corner cell
lies strictly in that sector, so the assigned occupant can be moved to
the vertex without disturbing any other point or changing any labels.
After doing this at all three vertices, apply the fixed-corner computation
below. When it forces the frame, each of the three vertices has a retained
frame neighbor at unit distance. The contacts are 22 with 2, 12 with 1,
and 17 with 15 in the figure's numbering. An original occupant at radius
$0<r<1$ would be at squared distance at most $1+r^2-r<1$ from that same
neighbor. Thus the original points already occupied the vertices.

There is also a weaker sufficient hypothesis. It suffices to find
seventeen distinct assigned points in the noncorner frame cells in the
table, all **outside** the three open unit sectors. Remove all points in
the sectors. At least nineteen points remain, including the seventeen.
Choose any two more survivors and add the three vertices. The computation
forces the same frame. Every extra survivor in the original packing is
at distance at least one from the vertices and the seventeen frame points.
The two cages together hold at most two such survivors. Consequently
exactly nineteen survived and each sector originally held a point. The
unit contacts again force the original vertices. A noncorner cell number
alone does not certify the outside-sector condition.

## Grid and exhaustive census

Use barycentric coordinates with sum $S=6\cdot65536$, in apex, right,
left order. Write $R=65536$. A cell label $(a,b,c)$ bounds each coordinate
between its label times $R$ and one unit of $R$ higher. List all triples
of nonnegative integers of sum 5 in lexicographic order, then those of
sum 4 in the same order. Number the list from zero. These describe the
two orientations of small triangles, including their common edges.
A mask is the sum of $2^i$ over occupied cells $i$.

For a difference $(x,y,-x-y)$ the squared distance in grid units is
$Q=x^2+xy+y^2$. The [grid checker](check22.py) proves by outward bounds
on square roots that

$$4976136350=V<(S/L)^2<V+1.$$

Thus a valid pair has $Q>V$, including at exact physical tangency.
Each point lies in the intersection of its coordinate intervals with
the sum plane. A vertex of this polygon fixes two interval endpoints.
The maximum squared distance over a pair of polygons occurs at a pair
of vertices by convexity. A one-sided cut rejects a whole closed slice
when all these vertex pairs satisfy $Q\le V$. A terminal pair applies
this test to the two entire remaining polygons.

The [census](census.py) checks all six coordinate permutations, producing
three distinct frame masks. For each mask there are 120 choices of two
other cells. These 360 masks form 64 symmetry classes. The
[20 obstruction traces](census.json) exclude 357 masks by the pair tests,
permutations and inclusion of occupied subsets. Exact placements witness
the other three masks. They form one orbit, represented by 46137331.
The [cage labels](grid-cages.md) also follow directly from the arc bounds.

## Inside the surviving cells

The [tree](tree-2-4.json) starts afresh on that representative with the
three corners fixed and only the cell bounds for all other points.
There are five splits and six leaves. At a split both closed halves of
one coordinate interval are checked, including their common endpoint.
Four leaves end with a pair test. One ends with an inconsistent linear
combination. The last reaches the certified neighborhood of the frame.

A linear cut for a pair asserts $a x+b y\ge c$ on every feasible
difference. To check a proposed cut, take the convex hull of all vertex
differences of the two polygons. If every difference is already on the
allowed side the cut is redundant. Otherwise clip the hull by
$a x+b y\le c$. Every clipped vertex is an original hull vertex or the
intersection of a hull edge with the cutting line. The
[checker](branchcheck.py) includes all crossings between vertex
differences on opposite sides, so it needs no assumption about adjacency.
It evaluates $Q\le V$ with integer cross multiplication. Convexity
certifies the whole discarded portion.

Within a batch, add nonnegative multiples of these pair slacks
$a x+b y-c$ to a signed coordinate objective scaled by $2^{36}$.
Maximizing the sum independently on each point polygon gives an upper
bound for that objective. Lower bounds round down and upper bounds round
up, retaining real coordinates. For the zero objective a strictly negative
upper bound is a contradiction. All bounds in a batch use the same
incoming polygons. The replay uses the stored integer multipliers and
ignores any numerical search decisions.

Finally, on the last leaf the checker takes the vertices of each frame
polygon and evaluates both Cartesian coordinates exactly in
$\mathbb Q(\sqrt3,\sqrt{11})$. The coordinates are affine in the grid
triple $(u,v,w)$. In the base-midpoint convention they are
$X=(v-w)L/(2S)$ and $Y=\sqrt3uL/(2S)$. The cage coordinates use
$\xi=X+2$, which gives the same differences. We first map the whole
packing to the representative orientation. This avoids any assumption
that the Cartesian norm is invariant under triangle symmetries.
Every frame point is within $1/20$ in each coordinate of the
corresponding labeled site. The [local certificate](refine.md) forces
all forty coordinates to agree. No such restriction is imposed on the
two remaining points. The cage argument now applies.

## Replay

Run `python -B replay.py` for the underlying frame and cages, then
`python -B verify_grid.py` and `python -B mutate_grid.py` with Python
3.11 or later. These use only the standard library. The
[receipt](grid-receipt.json) lists the branch counts, cell sets and
local contraction. The second grid command tests thirteen damaged
certificates and three clipping cases on a segment. This is a
computer-assisted geometric proof. The Lean result in this directory
certifies feasibility only.

Prepared and checked by OpenAI Codex for seshat1789.
