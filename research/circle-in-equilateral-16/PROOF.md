# Sixteen points in an equilateral triangle

**Claim.** Let $g$ be the unique root in $(1.62476357,1.62476358)$ of

$$
\begin{aligned}
0={}&9g^{10}+24g^9+115g^8+308g^7+454g^6+572g^5\\
&-680g^4-2800g^3-3188g^2-3328g-2096.
\end{aligned}
$$

Put $L=3+g$. The greatest possible minimum separation of 16 points in a closed equilateral triangle of side one is

$$
1/L \simeq 0.216227269309781821734634975396348971.
$$

The minimum side for 16 nonoverlapping unit disks is $2L+2\sqrt3\simeq12.713628774150546015$. Indeed the allowed centers lie in the triangle obtained by moving all three sides inward one unit. That reduces the side by $2\sqrt3$. Halving the center coordinates changes the required separation from two to one.

**Classification.** Up to relabeling and triangle symmetries, every optimum consists of one of two distinct 15-point frames and one point in a closed region bounded by three circular arcs. In the orientations below both frames admit exactly the same region. It has positive area. Moving the sixteenth point to a boundary position can add contacts.

![Two configurations with numbered sites and the enlarged three-arc region](frames.svg)

## Context

[Melissen and Schuur (1995), Figure 1 and §2](https://ris.utwente.nl/ws/portalfiles/portal/6509759/Melissen95packing.pdf#page=3) gave the two arrangements and observed the freedom of one point. [Moki and Julio's certificate, §§1 and 4](https://github.com/Hashirama1337s/moki-julio-circle-packing/tree/748869dd623bc69ebe2d8f9ad34110147e391757/proofs/triangle16) places the best separation in an interval narrower than $3.6\times10^{-34}$. It explicitly leaves undecided which of the two frames is optimal or whether both are.

Here the two frames satisfy the same exact closure equation. The proof uses a new global certificate, and its two replays do not require the earlier certificate. For comparison, [compare.py](compare.py) matches the two sets of 20 contacts and 13 wall incidences to the earlier data, checks all 30 coordinates of each normalized frame to within $10^{-33}$, and locates the common squared separation within each older interval. This comparison checks the correspondence, without assuming the earlier global argument.

## Exact construction and tie

Use oblique coordinates $(x,y)$ for the Cartesian point $(x/2+y,\sqrt3\,x/2)$. The squared length is $Q(x,y)=x^2+xy+y^2$. The third coordinate is $L-x-y$. Containment is precisely nonnegativity of all three coordinates. Squared distance is half the sum of squares of the three coordinate differences.

First take $r$ in the rational interval $[0.475713888265004,0.475713888265006]$ and define

$$
\begin{aligned}
t&=(\sqrt{4-3r^2}-r)/2, & g&=2r+t, & L&=3+g,\\
a&=2+r-t, & b&=(a+\sqrt{12-3a^2})/2,\\
u&=\sqrt{(4-(L-1-b)^2)/3}, & v&=(L-1+b-u)/2.
\end{aligned}
$$

The common sites in both frames are as follows.

| Site | Coordinates |
| --- | --- |
| 0, 1, 2 | $(0,0)$, $(L,0)$, $(0,L)$ |
| 3 | $((2a-b)/3,(2b-a)/3)$ |
| 4, 5 | $(a,0)$, $(0,b)$ |
| 6 | $(u,v)$ |
| 7, 8, 9 | $(0,L-1)$, $(1,L-1)$, $(2,L-2)$ |
| 10 | $(2-t,1+r+t)$ |

The remaining four fixed sites distinguish the two frames.

| Site | A | B |
| --- | --- | --- |
| 11 | $(2+r,r)$ | $(a+1,0)$ |
| 12 | $(2+r,1+r)$ | $(3+r,r)$ |
| 13 | $(L-1,0)$ | $(3,L-3)$ |
| 14 | $(L-1,1)$ | $(3-t,r+t)$ |

Write $P_i$ for site $i$. Use the single closure equation $Q(P_6-P_{10})=1$. The first checker verifies that all radicands stay positive on the starting interval and that the residual changes sign. It bisects 165 times with rational endpoints preserving the sign change. Continuity gives a root in the final bracket. The following calculations work for every such root.

Nineteen more unit lengths in each frame are identities. To check a proposed pair, reduce its squared distance minus one by substituting for $u^2$, $b^2$ and $t^2$ in that order, using

$$
3u^2+(L-1-b)^2=4,\qquad b^2-ab+a^2=3,\qquad t^2+rt+r^2=1.
$$

The identities explain the exact tie. For instance, the vector from site 11 to site 14 in B is $(-r,r+t)$ and has squared length $r^2+rt+t^2=1$. The only extra unit length requiring the scalar equation is common to both frames. Each checker establishes strict separation for all other pairs by outward interval arithmetic. The same extra point $F=(119/100,119/100)$ lies strictly inside the triangle and strictly farther than one from all sites in either frame. This gives two feasible 16-point packings at the same side.

## Eliminating the radicals

The second construction starts with $g$ in $[1.62476,1.62477]$. It takes $t=\sqrt{(4-g^2)/3}$, $r=(g-t)/2$, $a=5+3r-L$, $y=\sqrt{(4-a^2)/3}$ and $b=(a+3y)/2$. The same expression for $u$ then applies. These are the same relations since $g^2+3t^2=4$ and $y=(2b-a)/3$. This program performs its own sign isolation and symbolic checks.

To express the answer by one polynomial, [polynomial.py](polynomial.py) eliminates the radicals $u,y,t$ from the common closure equation in reverse order. At each step with $z=\sqrt{q}$ reduce the residual to $A+Bz$, then use $A^2-B^2q=0$. Clearing denominators and primitive normalization yields the displayed polynomial. Elimination could introduce other roots. Both side intervals obtained by bisection lie in the stated isolating interval after subtracting three. On this interval the program checks opposite endpoint signs and bounds the variation in the derivative by the sum of the absolute higher Taylor terms of the derivative about the left endpoint. This bound is smaller than the absolute derivative at the left endpoint. Thus the root here is unique.

[degree.py](degree.py) checks irreducibility modulo 43. The leading coefficient remains nonzero. For each $j=1,\ldots,5$, the reduction is coprime to $X^{43^j}-X$. A reducible degree-ten polynomial over this field would have an irreducible factor of degree $j\le5$, and every such factor divides $X^{43^j}-X$. This also proves irreducibility over the rationals. In particular $g$, $L$ and the optimum point separation $1/L$ have degree ten.


## Reduction with equality retained

Take any 16 points of separation **at least** $1/L$ in the unit triangle. Rescale to side $S=327680$ and write $\rho=S/L$. Use the same oblique triples at the new scale. They are nonnegative and sum to $S$. The ordinary squared distance is half the squared Euclidean norm of the triple difference. With $R=S/5=65536$, the checkers establish

$$
R^2 < V_0=5020197434 < \rho^2.
$$

The second strict inequality is essential to include equality. Both checkers use a rational upper bound on $L$ to certify it.

At each vertex consider points of distance **strictly less** than $\rho$. These three sectors are disjoint because $L>2$. Each contains at most one point. Indeed for radii $u\ge v$ the angle is at most $60^\circ$, so squared distance is at most $u^2+v^2-uv\le u^2<\rho^2$. Remove the points in the sectors, choose **any** 13 of the remaining points, then add all three vertices. The separation is still at least $\rho$, including for points on the circular boundaries of the sectors.

We first classify these configurations with fixed vertices. A later section reverses the replacement.

## Covering all occupancies

Label the cells by triples of nonnegative integers of sum 4, then sum 3, in lexicographic order within each sum, starting at index zero. A site with label $c$ satisfies $Rc_j\le x_j\le R(c_j+1)$ for each coordinate. Off the grid boundaries the three floors sum to either 3 or 4. The closed cells also cover the boundaries, by continuity. They are the small triangles of side and diameter $R$ in the five-fold subdivision.

Choose any containing label for a point on a grid boundary. The 16 labels must be distinct since $R<\rho$. The vertices have labels 0, 4 and 14, with their coordinates fixed exactly. The other 22 labels must have nine omissions, giving $\binom{22}{9}=497420$ possibilities. No symmetry of the unknown point set is assumed.

Each tree in the certificate needs only the indicated subset of occupied cells. All 1,720 trees together have 10,084 distinct supports after permutations of the three coordinates. Both programs check all 497,420 cases. One intersects the sets of proofs that avoid each of the nine holes. The other marks the supersets of every supported mask in a truth table. A local terminal tests just 15 occupied labels, so its conclusion fixes a frame and places no extra condition on the sixteenth site. All other terminals are contradictions.

## Bounding real coordinates

A site is enclosed by three lower and three upper integer bounds, together with the sum equation. These describe a polygon, possibly a segment or a point. Intersecting with a coordinate bound can tighten the other coordinates by the sum equation. Sites remain real. A split considers both closed sides of the cutting plane. A trim proves one closed side impossible using a pair distance, retaining the other side. Endpoints on the cut cannot escape both branches.

For the pair test, sort the coordinate differences $x\ge y\ge z$ so that $x+y+z=0$. Define $q(u,v)=u^2-uv+v^2$. The ordinary squared distance is $q(x,-z)$. Upper bounds $A\ge x$ and $B\ge -z$ give

$$
q(A,B)-q(x,-z)=(x-y)(A-x)+(y-z)(B+z)+q(A-x,B+z)\ge0.
$$

Try all six ordered choices of the two extreme coordinates using upper minus opposite lower. If all six estimates are at most $V_0$, the pair cannot occur. The second program checks every pair of polygon vertices instead, using convexity of squared distance in both points.

## Combining distance constraints

For differences $(X,Y,-X-Y)$ of two sites, ordinary squared distance is $X^2+XY+Y^2$. Certain steps use a list of necessary inequalities $aX+bY\ge c$. These are independently validated against the current polygons.

* The first program bounds all three differences coordinatewise and intersects that planar polygon with $aX+bY\le c$. It checks the quadratic bound $\le V_0$ at the feasible intersections of every two nonparallel bounding lines, using homogeneous integer coordinates. The polygon is bounded. If nonempty, its vertices are among those intersections even in dimensions zero and one. Convexity gives the bound throughout the denied region.
* The second program builds the convex hull of all differences of the two polygons' vertices. This is exactly the difference set, by taking products of the convex combination coefficients. It checks the retained vertices and rational edge crossings after clipping. It also accepts a row already valid throughout the difference set.

Write the certified rows as $h_r\ge0$. For a signed coordinate $f$ and nonnegative integer multipliers $w_r$, bound the affine expression

$$
2^{36} f+\sum_r w_r h_r
$$

above on the product of the current polygons. This gives an upper bound on $2^{36}f$ for every feasible packing. Each site's contribution is independent in this enlarged product. For three coefficients subtract their median and add the median times $S$ to the constant. The remaining positive and negative coefficients use their respective upper and lower bounds. The second checker maximizes directly over the vertices.

Divide the resulting integer by $2^{36}$ and round upward. Applying this to a negative coordinate rounds the resulting lower bound downward. All objectives in one batch use the same input polygons. A batch with zero objective and strictly negative maximum gives an immediate contradiction. No floating-point optimizer participates in the verification.

## The five surviving branches

There are five local terminals. In each, a subset of 15 sites lies within 149 in every coordinate of the nearest-integer reference sites for one oriented frame. The largest deviation of a box endpoint from its rounded site is 147. We use only the bound 149. Apply the inverse symmetry and order these sites by their frame indices.

Let $u_i$ be their reference triples at side $L$ and $d_i=p_i-\rho u_i$ their displacements at side $S$. Each displacement sums to zero. Displacements vanish at the three fixed corners, and an active wall forces the displacement in that coordinate to be nonnegative. Put $D=\max_{i,k}|d_{ik}|$ for these 15 sites only. Rounding gives $D\le150$.

For any contact, take $e=u_i-u_j$ and $h=d_i-d_j$. Since $e\cdot e=2$ and the new pair has separation at least $\rho$,

$$
2\rho e\cdot h + h\cdot h \ge 0.
$$

The three entries of $h$ sum to zero and have absolute value at most $2D$. Two have the same weak sign. Their squares sum to at most the square of the remaining entry, so $h\cdot h\le8D^2$. Rounding $10^8 e$ to the nearest integer vector $c$ with even a full unit of error allowed per component yields

$$
c\cdot h\ge -(4\cdot10^8 D/\rho+6)D\ge-920000D.
$$

Here $\rho>65536$. This includes the quadratic error for every point in the boxes.

The 20 contact forms and seven noncorner wall forms are $a_jd\ge-b_jD$, where $b_j$ is 920000 for a contact and zero for a wall. For each of the 72 signed noncorner coordinates $f$, the file weights.json gives nonnegative integers $\lambda_j$. Write $v=10^{17} f+\sum_j\lambda_j a_j$. Eliminating the third coordinates and omitting the fixed corners gives

$$
10^{17} f(d)\le\left(\lVert v\rVert_1+\sum_j\lambda_j b_j\right)D.
$$

The largest right-hand multiplier is 85763239556445912 for A and 56248581945082018 for B. The second program bounds the residual on each sum-zero triple by the range of its three coefficients times $D$, by subtracting the median. This gives respective margins of 14236760600373932 and 43751418423644065 below $10^{17}$. If $D>0$, one of the tested signed coordinates attains $D$, contradicting its bound. Thus $D=0$. Each anchored packing contains one of the two exact frames, with one site still to place.

## Undoing the corner replacement

A template is the 12 noncorner sites of an oriented frame. There are two frames times six symmetries. The programs check all 66 pairwise intersections of the sets of rounded triples. Each has size at most eight, which also bounds the intersection of exact templates. Equal points must have the same rounded triple, and each set has 12 different rounded triples.

If 14 or more sites survived the removal, fix any 14. Every 13-subset must contain a template by the anchored result. Two different templates within the 14 would intersect in at least $12+12-14=10$ sites, impossible. But a single template cannot belong to all the 13-subsets, whose intersection is empty. Thus exactly 13 sites survived, and each open sector held one point of the original set.

Each vertex of either frame has a unit-distance contact in the template before scaling. Site 0 touches 3, site 1 touches 13 in A or 12 in B, and site 2 touches 7. Suppose a removed point is at positive distance $s<\rho$ from its vertex. The two rays to the removed point and the contact make an angle of at most $60^\circ$. The squared distance between those two sites is at most $\rho^2+s^2-\rho s<\rho^2$, impossible. Every removed point was the vertex itself.

This proves optimality since each original packing under consideration has contacts at separation exactly $\rho$. The same overlap test shows that even if the remaining site touches other sites, the set of 13 noncorner sites cannot contain two distinct templates. Thus the frame and orientation are uniquely determined in a given optimal point set. In particular A and B give distinct families even after allowing relabeling and triangle symmetries.

## The full range of the movable site

Return to separation one in the triangle of side $L$. Put

$$
U=((a+b)/3,(a+b)/3),\quad V=P_{10}-(0,1),\quad H=P_5+P_{10}-P_6.
$$

Let $\Delta$ be the closed triangle with these three vertices. For **either** frame the possible positions of the extra site are exactly

$$
\mathcal C=\{p\in\Delta:Q(p-P_i)\ge1\text{ for }i=4,5,10\}.
$$

The three vertices are feasible. At $U$ the contacts are with 3, 4 and 5. At $V$ they are with 4, 10 and either 11 in A or 14 in B. At $H$ they are with 5 and 10. Indeed $P_6$ and $H$ are the two intersections of the unit circles about 5 and 10, exchanged by reflection in the midpoint of the two centers. Since $P_6$ is occupied, only the reflected intersection can be feasible. These incidences are exact. Both programs also check strict clearance from the remaining sites at each vertex and from all walls.

**Why every feasible point is in the triangle.** The first method in [cage.py](cage.py) examines intersections. If a point violates a side of $\Delta$, maximize the corresponding outward linear functional on the compact feasible set and then a linearly independent functional among the maximizers. The resulting point still violates that side and cannot be the midpoint of two distinct feasible points. At least two boundaries are active there. With just one wall or one circle, small motions in both directions along its tangent line remain feasible, and with no active boundary any direction works.

Wall pairs give the occupied corners. For a circle center with cyclic coordinates $(x,y,z)$, the intersections with the first wall have second coordinate $y+(x\pm\sqrt{4-3x^2})/2$. For centers differing by $(d_x,d_y)$ with $D_2=Q(d_x,d_y)$, add to their midpoint the two offsets

$$
\pm\sqrt{\frac{4-D_2}{12D_2}}\, (d_x+2d_y,-2d_x-d_y).
$$

We enclose all real branches, including possible tangencies. A branch is excluded only if it lies strictly outside a wall or strictly inside another unit disk. All 46 wall candidates in each frame are excluded. Of 94 and 96 circle candidates, respectively, exactly seven pairs in each frame have a surviving branch. The contacts already verified at $U,V,H$ account for all seven, with just one surviving branch per pair. This proves the containment.

The second method in [cage_alt.py](cage_alt.py) dilates $\Delta$ by two about the interior point $F$. For each of the three trapezoids between corresponding sides, the two inner vertices lie on the appropriate exclusion circle and the two outer vertices are strictly inside. Convexity excludes every point of the trapezoid outside $\Delta$. A recursive subdivision of $[0,8]^2$ covers the rest. Each terminal square is outside the board, strictly inside the dilated triangle, or strictly inside a forbidden disk. There are respectively 21, 15 and 79 such squares in A, and 21, 15 and 85 in B. All tests are sufficient on the entire closed square.

**Why the three remaining inequalities suffice.** Containment in the board follows by convexity. For each other center $c$ take a suitable vertex $r$ of $\Delta$. The first program checks the affine bound $Q(p-c)-Q(p-r)\ge1$ at all three vertices $p$, hence throughout $\Delta$. The second checks either a minimum at a vertex via directional derivatives or a separating side at sufficient distance. This allows the extra contacts at $U$ and $V$.

**Shape and extent.** The three disks cut off the sides $UV,VH,HU$, respectively for centers 4, 10 and 5. Their closed caps in $\Delta$ meet only at the shared vertices. Indeed, at the common vertex $r$ of two defining circles centered at $c_1,c_2$, the affine expression

$$
Q(p-c_1)+Q(p-c_2)-2-2Q(p-r)
$$

is zero at $r$ and strictly positive at the other two vertices, as checked by the first program. Thus both distances cannot be at most one anywhere else in $\Delta$. Each disk contains its corresponding side and meets the other two sides only at the endpoints of that side. The boundary of $\mathcal C$ consists of the three intervening circular arcs.

The second program verifies that the square of oblique coordinate radius $1/100$ about $F$ is feasible. The region is also star-shaped about $F$. For each of the three centers $c$, the first program verifies

$$
Q(F-c)>1+\max_{v\in\Delta} Q(F-v)
$$

by checking the three vertices. At any boundary point $p$ of this disk in $\Delta$, the derivative of squared distance in the direction $F-p$ equals $Q(F-c)-1-Q(F-p)>0$. A segment heading toward $F$ cannot enter a disk. Finally, $\Delta$ is the convex hull of $\mathcal C$ since all three vertices are feasible. Its longest side $UV$ gives the diameter of $\mathcal C$, strictly between $0.17405952$ and $0.17405953$ in the unit-separation scale.

## Scope

The historical constructions and the earlier enclosure are credited above. The finite argument builds on our [17-point proof](https://github.com/seshat1789/leaps-in-bounds/tree/a833d95de24ee7248c77687243b3b60288a469d8/research/circle-in-equilateral-17). OpenAI Codex prepared this contribution with separate verification tasks. The replays share the mathematical reduction and certificate data. This research release is offered for scrutiny. We make no priority claim and claim neither external peer review nor Lean verification.
