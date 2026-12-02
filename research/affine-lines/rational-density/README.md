# Rational approximation at incidence weight at most nine

Let a finite configuration consist of distinct labeled points in the real projective plane. Give a maximal line containing $m\ge 3$ points weight $m-2$. Sum these weights to obtain $w$.

**If $w\le 9$, every real realization can be approximated arbitrarily closely by rational realizations with exactly the same collinearities.** Local continuous choices of homogeneous representatives preserve all nonzero determinant signs as well. The threshold is sharp. The nine-point Perles configuration has one four-point line and eight three-point lines, giving weight ten. It has real realizations and requires irrational coordinates. Solymosi gives the related minimality result in terms of the number of points. [On Perles’ Configuration](https://doi.org/10.1137/24M1686851)

## Removing and restoring a point

Call a line with at least three points a rich line. Remove any point on at most two rich lines. The weight decreases by one for each of its incident rich lines. Suppose the remaining points have been approximated by rational points with the same incidences. With zero incident rich lines the deleted point can move freely near its old position. With one it can be approximated by a rational linear combination of two continuously chosen rational representatives spanning the corresponding secant. With two it is the intersection of two distinct secants, a continuous rational construction in a neighborhood of the original realization. The supporting points on each old secant remain distinct. All prescribed collinearities are restored. An open neighborhood avoids the finitely many determinant equalities and point collisions excluded in the original configuration. This also handles a rank drop on deletion. A collinear configuration has dense rational realizations, by approximating the line and the positions on it.

It remains to consider a core in which each point meets at least three rich lines. If it has $k$ points, its total rich-line incidence count $I$ satisfies $3k\le I=\sum m\le3w\le27$. Hence $k\le9$. The three distinct lines through each point require six other points, so $k\ge7$.

- At $k=7$, all points meet exactly three triple lines. Every pair occurs once. The only possible system is the Fano plane.
- At $k=8$, all points have degree three. Lines have size at most four, and any four-point lines are pairwise disjoint. Writing $t_i$ for the number of lines of size $i$ gives $3t_3+4t_4=24$. Thus $t_4$ is divisible by three, and disjointness allows at most two. All lines are triple lines. The pairs omitted by the triples form a perfect matching.
- At $k=9$, equality holds throughout the incidence inequalities. Every point belongs to three triple lines, and the unused pairs form a simple 2-regular graph. Its cycle lengths are $9$, $6+3$, $5+4$, or $3+3+3$.

The short exact-cover enumeration in `cores.py` fixes one unused-pair graph for each case and decomposes its complement into triples. It branches on the least unused pair, tries every available triple containing it, and removes that triple’s three pairs. A direct bijection search compares each output with the displayed representatives and distinguishes the representatives from one another. There are 30 decompositions for the seven-point case, eight for the eight-point case, and respectively 2, 6, 0, and 12 for the four nine-point graphs. These give one seven-point core, one eight-point core, and three nine-point cores. All five are checked without a larger oriented-matroid catalogue.

## Coordinates of the cores

Normalize any projective frame to $e_1,e_2,e_3,(1,1,1)$. A frame exists for each listed core because its four labels contain no required triple. Distinct model coordinates with that standard frame give the normalized realization space. Returning to the original frame uses a real projective transformation, which can itself be approximated by invertible rational matrices.

For the seven-point core the three diagonal points of the frame are forced. Their required collinearity has determinant of absolute value two. For the eight-point core, take labels 0, 1, 2, 3 as the frame and put point 4 at $(x,0,1)$. It differs from both ends of the line. The incidences determine the other three points by intersecting secants. The remaining collinearity requires $x^2-x+1=0$, which has no real root.

For each nine-point core listed in `nine-cores.json`, take 0, 1, 3, 6 as the frame. In the first two cores the two free points are $(1,0,x)$ and $(0,1,y)$. The third has free points $(1,x,0)$ and $(0,1,y)$. These parameters are finite on every admissible realization since the free points differ from the endpoints of their supporting lines. All other points are intersections of prescribed secants. The replay constructs those intersections and checks all 84 triple determinants. The required incidences leave the following parameter spaces.

1. $y=2-x$.
2. $x=-(y^2-y+1)/(y-1)$, with $y=1$ impossible.
3. The entire parameter plane.

The factors $x=0$ in the first two equations identify point 4 with point 0 and are excluded. Remaining inequalities specify open subsets of these parameter spaces. Rational parameter values are dense in every such subset. In an intersection calculation the raw cross product is nonzero at every admissible tuple. Removing a common polynomial factor leaves a representative that is still nonzero there, since the raw vector equals that factor times the new vector identically. Thus the charts cover exceptional parameters whenever they give actual configurations. Induction now restores all removed points.

## Consequence for ten points and nine affine lines

For ten spanning projective points every real type requiring irrational coordinates belongs to one of the following three disjoint, completely classified sectors.

| Incidence weight | Irrational projective types | Distinguished-label orbits | Affine chamber orbits |
|---|---:|---:|---:|
| 10 | 37 | 338 | 1,175 |
| 11 | 119 | 1,170 | 3,979 |
| At least 12 | 42 | 370 | 1,195 |
| **Total** | **198** | **1,878** | **6,349** |

Thus exactly **6,349** ten-point affine order types are realizable over the reals but require irrational coordinates. Order types identify relabelings and reflections, and may have collinear triples. For nine affine lines the corresponding difference is exactly **1,878** arrangement types. A rational projective realization has rational affine charts in every open chamber, and a rational change of coordinates can put any distinguished label at the projective dual of the horizon. Conversely, rational coordinates in such a chart or marking give a rational projective realization. Central and all-parallel exceptional arrangements admit integer line coefficients. The exact differences transfer bounds between the two fields even though their absolute totals are not yet known. [Weight ten](../weight-ten-fields) · [Weight eleven](../weight-eleven-fields) · [Higher weights](../dense-fields)

Run `python cores.py` and `python charts.py` in this directory. The latter uses SymPy for polynomial arithmetic. Run `python field_gap.py ../weight-ten-fields/reference.json ../weight-eleven-fields/reference.json ../dense-fields/full-reference.json` to check the arithmetic from the three field receipts. The coordinate work, independent enumeration, and replay were prepared with OpenAI Codex and GPT-6.2 Astra.
