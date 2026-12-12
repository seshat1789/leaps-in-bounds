# Nineteen points in an equilateral triangle

**Claim.** Let $b$ be the root of $2b^3-9b^2+7b+2=0$ in $(13/10,7/5)$, let $t=\sqrt{1+4b-4b^2/3}$ and put $L=3+t$. The largest minimum distance of 19 points in a closed equilateral triangle of side one is $1/L$. The configuration attaining this distance is unique up to triangle symmetries and relabeling.

Equivalently, the smallest side of an equilateral triangle containing 19 nonoverlapping unit disks is

$$
2L+2\sqrt3 \simeq 13.448054458479138.
$$

Indeed the disk centers belong to the triangle obtained by moving all three sides inward one unit. This reduces the side by $2\sqrt3$. Halving the center coordinates changes the required separation from two to one.

This is a computer-assisted proof. The two checkers in this directory replay the finite part in exact arithmetic. The geometric reasoning, including the passage from a packing with three fixed corners back to the original points, is given below.

## The construction

[Melissen (1993), Figure 2(r) and Table 1](https://doi.org/10.2307/2324212) and [Graham and Lubachevsky, Figure 5.11](https://arxiv.org/pdf/math/0406252#page=37) give the pattern. We use the latter's labels for the arrangement 19a. A triangle of ten sites rests above two rows of five and four. Their other two diagrams for 19 illustrate why checking a single contact graph would leave the global question open.

Use Cartesian coordinates with base midpoint at the origin and top vertex above it. Set $a=L/2$ and $Z=Y/\sqrt3$. The points have the following coordinates, with each row ordered from left to right.

| Sites | $X$ | $Z$ |
| --- | --- | --- |
| 13, 9, 5, 15, 17 | $-a,-b,0,b,a$ | $0$ |
| 11, 14 | $\pm(a+b)/2$ | $(3t+2b-3)/12$ |
| 12, 3 | $\pm b/2$ | $(3t^2+1-2b)/(12t)$ |
| 10, 6, 4, 16 | $-3/2,-1/2,1/2,3/2$ | $a-3/2$ |
| 1, 18, 2 | $-1,0,1$ | $a-1$ |
| 8, 19 | $-1/2,1/2$ | $a-1/2$ |
| 7 | $0$ | $a$ |

The polynomial is strictly decreasing over the indicated interval and changes sign there. The expressions for the intermediate heights follow by subtracting the corresponding squared-distance equations to a bottom site and a site in the row of four. Direct verification avoids assumptions about the branches of any equations solved along the way.

Both arithmetic checks establish containment and all 171 squared-distance inequalities. There are exactly 30 unit-distance pairs and 15 active wall constraints, counting each vertex twice. The exact construction is thus feasible at side $L$. Its reciprocal is approximately $0.200321458983438987$.

One check clears the factor $12t$ from coordinates and reduces products by the cubic and the equation for $t^2$. Nonzero signs are certified with rational intervals. The other, in local_audit.py, uses scaled coordinates in algebraic integers. For $B=2b$ and $T=3t$ we have

$$
B^3-9B^2+14B+8=0,\qquad T^2=9+18B-3B^2.
$$

Their field has degree at most six. For each sign test allowed to conclude zero, all conjugates of the integer expression have magnitude below $2^{46}$, by the explicit estimates in the code. A nonzero value would have magnitude greater than $2^{-230}$ since its field norm is a nonzero integer. This justifies exact zero tests using outward intervals. Rounding decisions are checked against both half-integer boundaries.

## Reduction with equality retained

Take any 19 points of separation **at least** $1/L$ in the unit triangle. Rescale to side $S=327680$ and write $\rho=S/L$. Use the coordinates

$$
(x,y,z)=(2Z,S/2+X-Z,S/2-X-Z).
$$

They are nonnegative and sum to $S$. The ordinary squared distance is half the squared Euclidean norm of the triple difference. With $R=S/5=65536$, the checkers establish

$$
R^2 < V=4308784949 < \rho^2.
$$

The second strict inequality is essential for uniqueness. Both checkers use a rational upper bound on $L$ to certify it.

At each vertex consider points of distance **strictly less** than $\rho$. These three sectors are disjoint because $L>2$. Each contains at most one point. Indeed for radii $u\ge v$ the angle is at most $60^\circ$, so squared distance is at most $u^2+v^2-uv\le u^2<\rho^2$. Remove the points in the sectors, choose **any** 16 of the remaining points, then add all three vertices. The separation is still at least $\rho$, including for points on the circular boundaries of the sectors.

We first classify these configurations with fixed vertices. The final section reverses the replacement.

## Covering all occupancies

Label the cells by triples of nonnegative integers of sum 4, then sum 3, in lexicographic order within each sum, starting at index zero. A site with label $c$ satisfies $Rc_j\le x_j\le R(c_j+1)$ for each coordinate. Off the grid boundaries the three floors sum to either 3 or 4. The closed cells also cover the boundaries, by continuity. They are the small triangles of side and diameter $R$ in the five-fold subdivision.

Choose any containing label for a point on a grid boundary. The 19 labels must be distinct since $R<\rho$. The vertices have labels 0, 4 and 14, with their coordinates fixed exactly. The other 22 labels must have six omissions, giving $\binom{22}{6}=74613$ possibilities. No symmetry of the unknown point set is assumed.

Each tree in the certificate needs only the indicated subset of occupied cells. All 6,019 trees together have 35,506 distinct supports after permutations of the three coordinates. Both programs check all 74,613 cases. One intersects the sets of proofs that avoid each of the six holes. The other marks the supersets of every supported mask in a truth table. A tree concluding with the local argument uses all 19 labels, so its conclusion specifies the full anchored configuration. Every other tree is an exclusion.

## Bounding real coordinates

A site is enclosed by three lower and three upper integer bounds, together with the sum equation. These describe a polygon, possibly a segment or a point. Intersecting with a coordinate bound can tighten the other coordinates by the sum equation. Sites remain real. A split considers both closed sides of the cutting plane. A trim proves one closed side impossible using a pair distance, retaining the other side. Endpoints on the cut cannot escape both branches.

For the pair test, sort the coordinate differences $x\ge y\ge z$ so that $x+y+z=0$. Define $Q(u,v)=u^2-uv+v^2$. The ordinary squared distance is $Q(x,-z)$. Upper bounds $A\ge x$ and $B\ge -z$ give

$$
Q(A,B)-Q(x,-z)=(x-y)(A-x)+(y-z)(B+z)+Q(A-x,B+z)\ge0.
$$

Try all six ordered choices of the two extreme coordinates using upper minus opposite lower. If all six estimates are at most $V$, the pair cannot occur. The second program checks every pair of polygon vertices instead, using convexity of squared distance in both points.

## Combining distance constraints

For differences $(X,Y,-X-Y)$ of two sites, ordinary squared distance is $X^2+XY+Y^2$. Certain steps use a list of necessary inequalities $aX+bY\ge c$. These are independently validated against the current polygons.

* The first program bounds all three differences coordinatewise and intersects that planar polygon with $aX+bY\le c$. It checks the quadratic bound $\le V$ at the feasible intersections of every two nonparallel bounding lines, using homogeneous integer coordinates. The polygon is bounded. If nonempty, its vertices are among those intersections even in dimensions zero and one. Convexity gives the bound throughout the denied region.
* The second program builds the convex hull of all differences of the two polygons' vertices. This is exactly the difference set, by taking products of the convex combination coefficients. It checks the retained vertices and rational edge crossings after clipping. It also accepts a row already valid throughout the difference set.

Write the certified rows as $h_r\ge0$. For a signed coordinate $f$ and nonnegative integer multipliers $w_r$, bound the affine expression

$$
2^{36} f+\sum_r w_r h_r
$$

above on the product of the current polygons. This gives an upper bound on $2^{36}f$ for every feasible packing. Each site's contribution is independent in this enlarged product. For three coefficients subtract their median and add the median times $S$ to the constant. The remaining positive and negative coefficients use their respective upper and lower bounds. The second checker maximizes directly over the vertices.

Divide the resulting integer by $2^{36}$ and round upward. Applying this to a negative coordinate rounds the resulting lower bound downward. All objectives in one batch use the same input polygons. A batch with zero objective and strictly negative maximum gives an immediate contradiction. No floating-point optimizer participates in the verification.

## The single surviving neighborhood

Every branch except one ends in an incompatible pair or a negative linear combination. The remaining branch places each site within 339 in every coordinate of the nearest-integer reference site, in one permutation of the construction. The observed largest deviation of a box endpoint from its rounded site is 59. Only the bound 339 is used.

Let $u_i$ be the unit-separation reference triples at side $L$, and $d_i=p_i-\rho u_i$ the displacements at side $S$. Each sums to zero. Displacements vanish at the three fixed corners, and an active wall forces the displacement in that coordinate to be nonnegative. Put $D=\max_{i,k}|d_{ik}|$. Rounding gives $D\le340$.

For any contact, take $e=u_i-u_j$ and $r=d_i-d_j$. Since $e\cdot e=2$ and the new pair has separation at least $\rho$,

$$
2\rho e\cdot r + r\cdot r \ge 0.
$$

The three entries of $r$ sum to zero and have absolute value at most $2D$. Two have the same weak sign. Their squares sum to at most the square of the remaining entry, so $r\cdot r\le8D^2$. Rounding $10000e$ to the nearest integer vector $c$ with even a full unit of error allowed per component yields

$$
c\cdot r\ge -(40000D/\rho+6)D\ge-220D.
$$

Use $\rho>65536$ for the last estimate. This includes the quadratic error for every point in the boxes.

The 30 contact forms and nine noncorner wall forms are $a_jd\ge-b_jD$, where $b_j$ is 220 for a contact and zero for a wall. For each of the 96 signed noncorner coordinates $f$, the file weights.json gives nonnegative integers $\lambda_j$. Write $v=10^9 f+\sum_j\lambda_j a_j$. Eliminating the third coordinates and omitting the fixed corners gives

$$
10^9 f(d)\le\left(\lVert v\rVert_1+\sum_j\lambda_j b_j\right)D.
$$

The largest right-hand multiplier over all tests is 956648433. The second checker bounds the residual on each sum-zero triple by the range of its three coefficients times $D$. This gives a largest multiplier of 956619318. Either estimate is strictly less than $10^9$. If $D>0$, one of the tested signed coordinates attains $D$, which contradicts its bound. Thus $D=0$, so the entire anchored configuration agrees with the reference.

## Undoing the corner replacement

All choices of 16 surviving sites, with the three vertices adjoined, give the reference up to one of at most six triangle symmetries. If at least 17 sites had survived, the 17 ways of deleting one from a fixed set of 17 would give 17 distinct unlabelled sets of 16 sites. At most six are possible. Exactly 16 sites survived, and each open sector therefore held one point of the original set.

Each vertex of the reference has a contact among the retained sites, for example $7$ with $8$, $13$ with $11$, and $17$ with $14$. Suppose a removed point is at positive distance $s<\rho$ from its vertex. The two rays to the removed point and the contact make an angle of at most $60^\circ$. The squared distance between those two sites is at most $\rho^2+s^2-\rho s<\rho^2$, impossible. Each removed point was therefore the vertex itself.

This establishes equality classification for the original points. The reference has contacts at separation exactly $\rho$, so a strict improvement is impossible. The disk version follows by scaling and the inward offset.

## Scope

The historical construction is credited above. The finite argument builds on our [17-point proof](https://github.com/seshat1789/leaps-in-bounds/tree/a833d95de24ee7248c77687243b3b60288a469d8/research/circle-in-equilateral-17). [Moki and Julio's related work](https://github.com/Hashirama1337s/moki-julio-circle-packing#readme) provides additional context on interval certification for small triangles. We make no priority claim. OpenAI Codex developed the proof and code with separate verification tasks. Both programs share the certificate and the mathematical reduction. The result is offered for independent scrutiny and has no claim of external peer review or Lean verification.
