# Eighteen points in an equilateral triangle

**Claim.** Let $L$ be the center-triangle side defined by the exact contact construction below. The largest minimum distance of 18 points in a closed equilateral triangle of side one is $1/L$. The configuration attaining this distance is unique up to triangle symmetries and relabeling.

| Quantity | Approximation |
| --- | ---: |
| Center-triangle side $L$ for separation one | 4.914844409542834530 |
| Maximum separation $1/L$ for side one | 0.203465240539123655 |
| Minimum outer side $2L+2\sqrt3$ for 18 unit disks | 13.293790434223423646 |

For the disk version the centers must lie in the triangle obtained by moving all three sides inward one unit. That reduces the side by $2\sqrt3$. Halving the center coordinates changes the required separation from two to one.

This is a computer-assisted argument. The mathematical reduction and two exact reconstructions are detailed here. The accompanying programs check all finite exclusions.

## A close competitor

[Melissen and Schuur (1995), §4 and Figure 3](https://ris.utwente.nl/ws/portalfiles/portal/6509759/Melissen95packing.pdf#page=4) proposed this packing and highlighted the difficulty of distinguishing it from a symmetric configuration with separation $(9-\sqrt{33})/16$. We use the labels of 18a in [Graham and Lubachevsky, Figure 2.2](https://arxiv.org/pdf/math/0406252#page=7). Their three other diagrams illustrate the competing value. The exact intervals below give

$$
0.00000040594 < 1/L - (9-\sqrt{33})/16 < 0.00000040595.
$$

The first verifier checks this by squaring positive rational bounds for $\sqrt{33}$. The comparison illustrates the required precision. The global proof allows arbitrary configurations, including ones unrelated to any published diagram.

## First reconstruction by a scalar equation

Put $h=\sqrt3/2$. In Cartesian coordinates, let $J(x,y)=(-y,x)$ and let $T$ rotate a vector clockwise by $60^\circ$. For two distinct points at distance less than two put

$$
M_\pm(A,B)=\frac{A+B}2\pm\sqrt{\frac1{|B-A|^2}-\frac14}\ J(B-A).
$$

Both outputs are at distance one from both inputs, by orthogonality. For a tentative side $\ell$ set

$$
P_5=(0,0),\quad P_6=(\ell,0),\quad P_3=(\ell/2,h\ell),\quad
P_{13}=(1,0),\quad P_{18}=(2,0),\quad P_7=(\ell-1,0).
$$

Take $e=(-1/2,h)$ and compute the remaining points in the indicated order.

1. $P_{16}=(1/2,h)$ and $P_{17}=P_6+e$.
2. $P_4=M_+(P_{18},P_7)$ and $P_8=P_4+P_{17}-P_7$. The latter completes a rhombus.
3. Put $s=2(P_8-P_6)\cdot e-1$, then $P_{14}=P_6+se$ and $P_{10}=P_{14}+e$. Reflecting $P_{17}$ about the projection of $P_8$ to the right wall preserves the unit distance to $P_8$ and gives $P_{14}$.
4. Set $P_9=M_-(P_3,P_{10})$ and $v=P_{10}-P_9$. Take $P_{12}=P_9+Tv$ and $P_{11}=P_9+T^2v$. These are equilateral completions. With $d=\ell-s-1$ and $u=\sqrt{1-d^2/4}$, substitution gives $P_{11}=P_3-(d/2+\sqrt3\,u)(1/2,h)$, exactly on the left wall.
5. $P_1=M_-(P_{16},P_{11})$, $P_2=M_+(P_1,P_{18})$, $P_{15}=M_+(P_2,P_8)$. The near-wall site 1 is strictly inside the triangle.

The remaining equation is $|P_{15}-P_{12}|^2-1=0$. Starting on $[4.9148444095428,4.9148444095429]$, construction.py verifies positive radicands and denominators on the entire interval and opposite signs at the two ends. It performs 52 rational bisections preserving the sign change. The final bracket is

$$
\left[
\frac{221344914514010750222339875187}{45035996273704960000000000000},
\frac{55336228628502687555584968797}{11258999068426240000000000000}
\right].
$$

Take $L$ to be any root in this bracket. Existence follows from continuity. All the calculations below apply to every root in the bracket. Since each yields the optimum, they determine the same $L$.

The formulas establish 25 unit lengths identically. The scalar equation supplies the 26th. The verifier checks the other 127 pairs strictly and verifies each of the 54 wall conditions, using the identities for the 14 active walls. An interval containing zero only checks consistency for the equalities. Their proofs are the geometric identities just given.

## Second reconstruction by a contraction in 31 variables

Use oblique coordinates $(x,y)$ for the Cartesian point $(x/2+y,hx)$. The third coordinate is $z=\ell-x-y$. Containment is nonnegativity of the triple. The squared length of a difference $(u,v)$ is $u^2+uv+v^2$, which is half the squared norm of $(u,v,-u-v)$.

Fix the vertices 5, 6 and 3. Use as unknowns both oblique coordinates of the other 15 sites and the side $\ell$. The system $F$ in contact_system.py has 26 equations setting the squared distances of the listed pairs to one. It also sets $x=0$ at sites 7, 13 and 18, and $z=0$ at sites 10 and 14.

Rounded Newton steps provide only a proposed rational center $p$. Let $\delta=10^{-33}$, and write $F(p+w)=F(p)+J_p w+Q(w)$ where $J_p$ is the exact Jacobian. Centered differences are exact on these quadratic equations. The program computes and verifies a rational inverse $B$ of $J_p$.

On the closed maximum-norm ball of radius $\delta$, each perturbed coordinate difference changes by at most $2\delta$. Hence each quadratic remainder is bounded by $12\delta^2$ and has Lipschitz constant at most $24\delta$. The five linear remainders vanish. Let $b_i$ be the sum of absolute entries in row $i$ of $B$ over the 26 distance equations. The program checks for each $i$

$$
|(BF(p))_i|+12\delta^2 b_i < \delta,\qquad 24\delta b_i<1.
$$

Thus $w\mapsto -B(F(p)+Q(w))$ is a contraction of the closed ball into itself. Its unique fixed point there gives a solution of $F(p+w)=0$.

Three more walls follow from unit triangles. The clockwise rotation in these oblique coordinates is $T(a,b)=(-b,a+b)$. The ordered pair of a nonzero vector and its clockwise image has positive determinant in this coordinate basis. The program certifies the four required determinant signs over the whole ball.

* The counterclockwise image of $P_{13}-P_5=(0,1)$ is $P_{16}-P_5=(1,0)$. The clockwise image of $P_7-P_6=(0,-1)$ is $P_{17}-P_6=(1,-1)$. Thus sites 16 and 17 lie on the appropriate walls.
* Write $P_{10}-P_9=(a,b)$ and $P_3-P_{10}=(q,-q)$ with $q>0$. Equal distances from 9 to 3 and 10 give $q(a-b+q)=0$. Hence $b-a=q$. Two clockwise turns carry $(a,b)$ to $P_{11}-P_9=(-a-b,a)$. It follows that $y_{11}=q-b+a=0$.

The second checker certifies all other wall and pair inequalities by bounding their variation across the ball. Both reconstructions provide their own rounded reference maps, their own rounded contact coefficients and their own side bounds. Agreement of rounded coordinates serves as a diagnostic. The two complete optimality arguments imply equality of the exact sides, because each attains the best possible separation.

## Reduction with equality retained

Take any 18 points of separation **at least** $1/L$ in the unit triangle. Rescale to side $S=335544320$ and write $\rho=S/L$. Use the same oblique triples at the new scale. They are nonnegative and sum to $S$. The ordinary squared distance is half the squared Euclidean norm of the triple difference. With $R=S/5=67108864$, the checkers establish

$$
R^2 < V=4661012155825700 < \rho^2.
$$

The second strict inequality is essential for uniqueness. Both checkers use a rational upper bound on $L$ to certify it.

At each vertex consider points of distance **strictly less** than $\rho$. These three sectors are disjoint because $L>2$. Each contains at most one point. Indeed for radii $u\ge v$ the angle is at most $60^\circ$, so squared distance is at most $u^2+v^2-uv\le u^2<\rho^2$. Remove the points in the sectors, choose **any** 15 of the remaining points, then add all three vertices. The separation is still at least $\rho$, including for points on the circular boundaries of the sectors.

We first classify these configurations with fixed vertices. The final section reverses the replacement.

## Covering all occupancies

Label the cells by triples of nonnegative integers of sum 4, then sum 3, in lexicographic order within each sum, starting at index zero. A site with label $c$ satisfies $Rc_j\le x_j\le R(c_j+1)$ for each coordinate. Off the grid boundaries the three floors sum to either 3 or 4. The closed cells also cover the boundaries, by continuity. They are the small triangles of side and diameter $R$ in the five-fold subdivision.

Choose any containing label for a point on a grid boundary. The 18 labels must be distinct since $R<\rho$. The vertices have labels 0, 4 and 14, with their coordinates fixed exactly. The other 22 labels must have seven omissions, giving $\binom{22}{7}=170544$ possibilities. No symmetry of the unknown point set is assumed.

Each tree in the certificate needs only the indicated subset of occupied cells. All 7,387 trees together have 43,785 distinct supports after permutations of the three coordinates. Both programs check all 170,544 cases. One intersects the sets of proofs that avoid each of the seven holes. The other marks the supersets of every supported mask in a truth table. A tree concluding with the local argument uses all 18 labels, so its conclusion specifies the full anchored configuration. Every other tree is an exclusion.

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
2^{64} f+\sum_r w_r h_r
$$

above on the product of the current polygons. This gives an upper bound on $2^{64}f$ for every feasible packing. Each site's contribution is independent in this enlarged product. For three coefficients subtract their median and add the median times $S$ to the constant. The remaining positive and negative coefficients use their respective upper and lower bounds. The second checker maximizes directly over the vertices.

Divide the resulting integer by $2^{64}$ and round upward. Applying this to a negative coordinate rounds the resulting lower bound downward. All objectives in one batch use the same input polygons. A batch with zero objective and strictly negative maximum gives an immediate contradiction. No floating-point optimizer participates in the verification.

## The remaining neighborhood

There is one local terminal. Its boxes place every point near one orientation of the construction. Use the printed labels for what follows. Set $B_i=30000$ for sites 2, 12 and 15, $B_i=2000$ for the other nonvertices and $B_i=0$ at the vertices. These different radii allow larger motions of the three most sensitive sites in the preliminary bounds.

Let $u_i$ be the unit-separation triples at side $L$. The local terminal requires each nonvertex within $B_i-1$ in each coordinate of the **rounded** reference $\rho u_i$. Rounding is to the nearest integer. The largest observed error from a rounded coordinate was 14898, and the checkers test each individual radius. Corners are exact.

With displacements $d_i=p_i-\rho u_i$, let

$$
D=\max_{i,k\,:\,B_i>0}\frac{|d_{ik}|}{B_i}.
$$

We have $D\le1$. Each displacement sums to zero and active wall displacements are nonnegative in the corresponding coordinate. For a contact let $e=u_i-u_j$, $r=d_i-d_j$ and $H=B_i+B_j$. Since $e\cdot e=2$,

$$
2\rho e\cdot r+r\cdot r\ge0.
$$

The entries of $r$ sum to zero and have absolute values at most $HD$. Two have the same weak sign. Their squares sum to at most the square of the remaining entry. Thus $r\cdot r\le 2H^2D^2$. For the nearest integer triple $c$ to $10^8e$ we get

$$
c\cdot r\ge-\left(10^8 H^2/R+3H\right)D
$$

using $D^2\le D$, $\rho>R$ and even allowing one unit of error per rounded component.

The 26 contact forms and eight noncorner wall forms therefore satisfy $a_jd\ge-b_jD$, with $b_j$ given by the parenthesis above for contacts and zero for walls. For each of the 90 signed noncorner coordinates $f$, weights.json supplies nonnegative integers $\lambda_j$. Write $v=10^{17} f+\sum_j\lambda_j a_j$. Eliminate third coordinates and omit the fixed corners. Then

$$
10^{17}f(d)\le\left(\sum_{i,k}|v_{ik}| B_i+\sum_j\lambda_j b_j\right)D.
$$

The first program divides the parenthesis by $10^{17}$ and rounds up. For every signed coordinate at site $i$ the result is smaller than $B_i$. The largest ratio of this ceiling to its radius is $2536/30000$, at site 12. The second program retains all three coefficients at a site and bounds the residual by their range times $B_iD$, by subtracting the median. It too obtains strict contraction for each coordinate.

If $D>0$, one of the tested signed coordinates would equal $B_iD$, a contradiction. So $D=0$, fixing the full reference arrangement.

## Recovering the original packing

Every choice of 15 surviving sites with the three vertices adjoined must agree with the reference up to one of at most six triangle symmetries. If at least 16 sites survived, the 16 ways of deleting one from a fixed set of 16 would give 16 distinct unlabelled sets of 15. This is impossible. Exactly 15 survived, so each open sector held one original point.

Every vertex of the reference has a unit contact with a nonvertex, for example $3$ with $9$, $5$ with $13$, and $6$ with $7$. This contact is at distance $\rho$ in the scaled triangle. If a removed point is at positive distance $s<\rho$ from its vertex, its direction makes an angle at most $60^\circ$ with the contact direction. Its squared distance to the contact is at most $\rho^2+s^2-\rho s<\rho^2$, a contradiction. Each removed point was the vertex itself.

This proves uniqueness up to symmetry and relabeling. Since the configuration has contacts, a strict improvement is impossible.

## Scope

The historical construction is credited above. The proof uses a finer grid of integer endpoints and unequal local radii in the [19-point method](https://github.com/seshat1789/leaps-in-bounds/tree/7a9bddc07f119ee006776b9e1d73a393a1dba8a2/research/circle-in-equilateral-19). We make no priority claim. OpenAI Codex developed the argument and software with separate verification tasks. Both programs share the certificate and the mathematical reduction. The result is offered for scrutiny without a claim of external peer review or Lean verification.
