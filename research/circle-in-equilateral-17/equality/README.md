# Every optimal packing of seventeen equal disks in an equilateral triangle

**Result.** Up to symmetries of the triangle and permutations of the disks, there are two isolated packings and one continuous family. These are precisely B, C and the family of A in [Melissen and Schuur (1995), Figure 2](https://ris.utwente.nl/ws/portalfiles/portal/6509759/Melissen95packing.pdf#page=5). In A, sixteen centers stay fixed and the last one can move in a closed region bounded by a line segment and two circular arcs. Its whole range is given below.

![The three families, an exact subdivision of the center triangle and the movement region](families.svg)

The upper diagrams show unit disks inside a triangle of side $6+4\sqrt3$. The geometry below them uses the triangle of centers and halves all distances, giving **unit separation** and side $L=3+\sqrt3$. The lower left diagram shows the entire triangle available for centers. The lower right diagram enlarges the small green region.

This extends the [optimality proof](../PROOF.md). That argument ruled out every strict improvement. The same finite certificate handles equality, provided we change the corner reduction and establish which points can move. The existing Lean lower bound proves optimality. The classification here is a separate computer-assisted argument.

## Replay

Download the [parent directory](../) including this subdirectory. With Python 3.10 or later and its standard library, run the following from the parent directory.

~~~sh
python equality/classify.py
python independent.py cover.json.gz
python equality/intersections.py
~~~

The first command checks the pinned input hashes, replays all 279 trees and both local arguments, checks the oriented templates and verifies the planar subdivision. The second independently replays the global inequalities and coverage of all 319,770 cell assignments. The third uses boundary intersections to check the hull of the movement region without the subdivision. See [the receipt](receipt.json) for file hashes and results. The illustration can be regenerated with the optional command `python equality/draw.py`. Only the illustration uses approximate positions.

## Keeping equality in the global proof

Write $S=327680$, $\rho=S/L$ and $V=4795137577$. Rescale a packing to side $S$, now with all distances **at least** $\rho$. The global pair tests exclude distances of square at most $V$. This remains valid because the inequality $V<\rho^2$ is strict. Indeed $2S^2-6V$ is positive and

$$
(2S^2-6V)^2-3S^4=11928198244>0.
$$

At each vertex discard any points **strictly** within distance $\rho$. A sector of angle $60^\circ$ with radii less than $\rho$ has all pairwise distances less than $\rho$. At most one point is discarded per vertex, and the sectors are disjoint. Choose **any** 14 survivors and add the three vertices. The separation is still at least $\rho$.

The closed cells, splits and trims in the [original proof](../PROOF.md) therefore apply unchanged. At the local terminals, the reference contacts now give weak inequalities. With reference difference $e$ and displacement difference $u$ these read

$$
2\rho e\cdot u + u\cdot u\ge0.
$$

Let $D$ be the maximum absolute displacement coordinate over just the sites in the terminal. The same bounds $D\le1700$ and $u\cdot u\le8D^2$ apply. For the rounded contact vector $c$ at scale 10000 we have $c\cdot u\ge-(40000D/\rho+6)D\ge-1000D$. The weights give a strict contraction of each signed coordinate because the multipliers are at most 946460070, 946450270 and 846510656 over $10^9$ for A, B and C respectively. This forces $D=0$.

Thus every anchored packing contains one of the three exact reference frames. A fixes sixteen sites and leaves one to place. B and C fix all seventeen.

## Reversing the corner replacement

A template consists of the noncorner sites of an oriented reference frame. Permute the three sum-plane coordinates of each frame in all six ways and merge equal sets. Coordinates lie in $\mathbb Q(\sqrt3)$, so set equality is exact. The two coordinate descriptions are cross-checked by [classify.py](classify.py).

| Frame | Oriented templates | Sites per template | Pair contacts including corners | Wall incidences |
| --- | ---: | ---: | ---: | ---: |
| A | 3 | 13 | 26 | 14 |
| B | 6 | 14 | 27 | 15 |
| C | 3 | 14 | 29 | 14 |

Each corner counts twice in the last column. A counts only the fixed sites. The minimum sizes of unions of **distinct** templates are as follows.

| Pair | AA | AB | AC | BB | BC | CC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Minimum union | 18 | 15 | 16 | 16 | 15 | 19 |

Suppose 15 or more points survived. Fix any set of 15 survivors. Every 14-subset must contain a template by the anchored result. At most two templates fit in the 15-set, since only AB and BC can coexist there, and no three types are pairwise compatible. If there are two templates they share at least $13+14-15=12$ sites. Delete one shared site, or any template site if there is just one template. The remaining 14 points contain no template, a contradiction.

Exactly 14 points survive. Each sector originally held a point. Every reference corner has a retained contact at distance $\rho$, as checked by the program. A removed site at positive distance $s<\rho$ from its vertex would have squared distance at most $\rho^2+s^2-\rho s<\rho^2$ from that contact by the angle bound. Thus each removed point was the vertex itself.

The union table shows that the 14 noncorner points determine exactly one oriented template, even when the remaining site of A makes extra contacts. This rules out any coincidence between different families.

## The free site in A

Return to separation one. Orient the frame so the free site is near the base. Put

$$
h=\sqrt3/2,\qquad b=h+1/2,\qquad a=b+1=L/2,\qquad r=b-1.
$$

Use the base midpoint as origin. The fixed sites are as follows, with lowercase letters denoting reflection in the vertical axis.

| Site | Position | Reflected site |
| --- | --- | --- |
| $D$ | $(b,0)$ | $d$ |
| $E$ | $(a,0)$ | $e$ |
| $F$ | $(a-1/2,h)$ | $f$ |
| $G$ | $(h,h)$ | $g$ |
| $H$ | $(0,b)$ | itself |
| $I$ | $(b,2h)$ | $i$ |
| $J$ | $(1/2,b+h)$ | $j$ |
| $K$ | $(1/2,b+h+1)$ | $k$ |
| $O$ | $(0,b+2h+1)$ | itself |

The allowed positions are exactly

$$
|x|\le r,\qquad 0\le y\le h-\sqrt{1-(h-|x|)^2}.
$$

### Excluding the exterior

Leave the central trapezoid $dDGg$ aside. The rest of the board is covered by the following faces.

* On the right take $EFD$, $DFG$, $FIG$, $IJHG$ and $IKJ$, then include their mirrors on the left.
* In the middle use $gGH$, $HJj$, $jJKk$ and $kKO$.

[tiling.py](tiling.py) verifies the subdivision directly. All faces, including the trapezoid, are strictly convex with counterclockwise vertex order after reversing the reflected faces. The interior oriented edges cancel in pairs. The remaining edges subdivide the oriented triangle boundary in increasing order. Winding numbers therefore sum to one inside the board away from edges. The closed faces cover the edges as well by continuity.

In each of the eleven triangles a vertex is at distance one from both other vertices. Every point of that triangle is strictly inside the open unit disk about this vertex except possibly the two other vertices, which are occupied. This uses strict convexity of the disk. In each of the three unit squares, a nearest vertex is at distance at most $1/\sqrt2$. This excludes the entire exterior and the shared edges.

Inside the trapezoid, the portion with $x\ge h$ is the triangle with vertices $(h,0),D,G$. All except $G$ lie strictly inside the unit disk about $D$, and $G$ is occupied. Reflect for $x\le-h$. For $0\le x\le h$ and $0\le y\le h$, the necessary inequality $(x-h)^2+(y-h)^2\ge1$ forces $x\le r$ and exactly the displayed upper bound on $y$. Reflect for negative $x$.

Conversely, the displayed range lies in the central rectangle $[-h,h]\times[0,h]$ inside the trapezoid. It clears both $G$ and $g$. Its highest point is $(0,r)$. Every other fixed site has height at least $b$ or absolute horizontal coordinate at least $b$, so the distance to it is at least $b-r=1$. At the peak, the contacts are with $G,g,H$. At the right endpoint $(r,0)$ they are with $G,D$ and the base. The left endpoint is the reflection.

### A second enclosure check

[intersections.py](intersections.py) maximizes $y+x$ and $y-x$ over the compact feasible set by enumerating candidates. Neither functional is constant on a board edge. A maximum must be at a boundary intersection or a stationary point on a circle. The program tests 3 wall pairs, 52 wall-circle candidates, 108 circle-circle candidates and 64 stationary points, with multiplicity. For a quantity $A+B\sqrt W$ over $\mathbb Q(\sqrt3)$, signs of $A,B,W$ and, where needed, $A^2-B^2W$ determine its sign exactly.

The only feasible boundary intersections are the two endpoints and the peak. The two additional feasible stationary candidates also satisfy $y+|x|\le r$. Thus the convex hull is the triangle through these three points. Inside that hull the same two disk constraints give precisely the arcs above.

## Size, symmetry and components

The diameter is the base length $2r=\sqrt3-1$ since the convex hull is a right isosceles triangle and the endpoints are attained. The area in the unit-separation scale is

$$
2hr-2\int_{1/2}^{h}\sqrt{1-t^2}\,dt
=\frac32-\frac{\sqrt3}{2}-\frac{\pi}{6}.
$$

The region is path connected. Each point can move vertically down to the base and along the base. The only symmetry of this oriented frame besides the identity is reflection across the vertical axis, by the orbit count. Up to triangle symmetry the half with $x\ge0$ parametrizes the family without duplication.

For unordered sites on a fixed board there are **twelve connected components**. The three oriented copies of A give three disjoint compact connected sets. The six copies of B and three of C give nine isolated points. These sets exhaust the optima and are pairwise disjoint by the template argument. Finitely many disjoint compact subsets of the metric space of unordered point sets have positive pairwise distances. Modulo triangle symmetry just three components remain.

OpenAI Codex prepared this argument and code with separate verification tasks. The historical arrangements are credited above. This classification has not been independently peer reviewed or formalized in Lean. No priority claim is made.
