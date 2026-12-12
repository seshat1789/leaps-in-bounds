# Seventeen separated points in an equilateral triangle

**Claim.** An equilateral triangle accommodating 17 points at pairwise distances at least one must have side at least $L=3+\sqrt3$. This is attainable. Equivalently, the smallest equilateral triangle containing 17 nonoverlapping unit disks has side $6+4\sqrt3$.

This is a computer-assisted argument. Its finite steps are recorded in two data files, and two implementations check the arithmetic. It does not classify the cases of equality. Outside review is welcome.

## The construction and the question

[Melissen and Schuur (1995), §3, Figure 2](https://ris.utwente.nl/ws/portalfiles/portal/6509759/Melissen95packing.pdf#page=4) give three arrangements, denoted below by A, B and C in figure order. One point in A can move. That observation matters because even an exhaustive exclusion of isolated better arrangements would leave a gap if the movable point were treated as fixed.

For C, use Cartesian coordinates about the midpoint of the base. Put $a=L/2$, $b=a-1$ and $H=\sqrt3 a$.

| Height | Horizontal coordinates |
| --- | --- |
| $0$ | $-a,-b,b,a$ |
| $1/2$ | $-1/2,1/2$ |
| $\sqrt3/2$ | $1/2-a,a-1/2$ |
| $b$ | $-1,0,1$ |
| $a$ | $-1,0,1$ |
| $H-\sqrt3/2$ | $-1/2,1/2$ |
| $H$ | $0$ |

The checkers verify all 136 pair distances and triangle containment exactly. For B move $(-1/2,1/2)$ to $(2-a,0)$. For the 16-site core of A start from B, omit $(-1,a)$ and move $(-1,b)$ to $(-\sqrt3/2,\sqrt3/2)$. No constraint on the seventeenth site is used in the local argument for A.

For unit disks the center triangle is the inward parallel triangle at distance one. This reduces the side by $2\sqrt3$. Dividing center coordinates by two changes the required separation from two to one. Hence the disk answer is $2L+2\sqrt3$.

## From any strict improvement to 8 holes

Suppose there were a configuration of 17 separated points on a smaller side. Scale this triangle to side $S=327680$ so all distances become **strictly larger** than $\rho=S/L$. Use triples $(x,y,z)$ of nonnegative real numbers of sum $S$. They are the distances to the sides multiplied by $2/\sqrt3$. In the Cartesian convention of the table the map is
$$
(X,Y)\longmapsto (2Y/\sqrt3,S/2+X-Y/\sqrt3,S/2-X-Y/\sqrt3).
$$
Ordinary squared distance is half the sum of squared coordinate differences.

Within distance $\rho$ of a vertex, the triangle lies in a sector of angle $60^\circ$. Two points of such a sector are at distance at most $\rho$. Indeed if their radii satisfy $u\ge v$, their squared distance is at most $u^2+v^2-uv\le u^2$. Thus each closed sector contains at most one point. Discard its occupants, retain any 14 of the remaining points and adjoin the three vertices. The retained points lie strictly outside all three sectors, and distinct vertices are farther apart than $\rho$.

Let $R=S/5=65536$. Label the 25 cells by triples of nonnegative integers of sum 4, then sum 3, in lexicographic order within each sum. The indices start at zero. For label $c$, a point in the cell satisfies $Rc_i\le x_i\le R(c_i+1)$ for each coordinate. This is the ordinary triangular grid cut out by coordinate planes at multiples of $R$. In particular, away from grid lines the floors sum to either 3 or 4, and the closed cells cover their boundaries by continuity. Every cell has side and diameter $R<\rho$. Assign points on boundaries to any containing cell. The 17 assigned cells must be distinct and indices 0, 4 and 14 contain the corresponding exact vertices.

There are $\binom{22}{8}=319770$ choices of unoccupied cells. No assumption of symmetry, rationality, or contact with a neighbor has been made about the other 14 points.

## Finite distance tests

We use $V=4795137577\le\rho^2=S^2(2-\sqrt3)/6$, checked by squaring positive quantities. For each occupied label store six integer endpoints enclosing a polygon on the plane of sum $S$. An inequality on one coordinate can tighten the other bounds using this sum. The coordinates being bounded remain real throughout.

To test two polygons, order the coordinate differences $x\ge y\ge z$, with $x+y+z=0$. The ordinary squared distance is $Q(x,-z)$ for $Q(u,v)=u^2+v^2-uv$. Given upper bounds $A\ge x$ and $B\ge -z$ from the coordinate intervals, one has
$$
Q(A,B)-Q(x,-z)=(x-y)(A-x)+(y-z)(B+z)+Q(A-x,B+z)\ge0.
$$
Try all six ordered choices of the two extremes, taking upper minus opposite lower, truncated below by zero. If all six tests give $Q(A,B)\le V$ these two labels cannot coexist. The second checker uses every pair of polygon vertices instead. Convexity of squared distance in each argument gives the same sufficient conclusion.

A trim cuts one polygon at an integer threshold and proves that the discarded **closed** side is impossible by such a pair test. A fork checks both closed sides recursively. A terminal proves a pair impossible or places every required site inside one of the neighborhoods below. Every possible configuration must survive at least one branch of each split. Replaying a tree needs only the indicated occupied cells.

All 279 trees together have 155,679 trims, 6 forks, 282 pair terminals and 3 local terminals. Their masks give 1,623 distinct sets of required labels under permutations of the three axes. To check coverage, start with no holes specified. Find a required set disjoint from the specified holes. Any putative counterexample must omit at least one cell of this set, excluding the fixed corners. Branch on every such additional hole. At eight holes the disjoint required set already contradicts the assignment. The recursion visits 81,604 distinct partial omissions. The independent program instead marks every superset of every obstruction and tests each of the 319,770 full occupancies.

## Excluding all three neighborhoods

For the references use the same sum-plane map with $L$ in place of $S$. Let the unit-separation reference triples be $u_i$. A local terminal places the required points $p_i$ within 1699 in each coordinate of the **rounded** grid sites $\rho u_i$. Rounding is to the nearest integer and uses exact arithmetic in $\mathbb Q(\sqrt3)$. Therefore the displacements $d_i=p_i-\rho u_i$ have maximum absolute coordinate $D\le1700$. Only the 16 required sites enter this maximum for A. Each displacement sums to zero. The fixed corners have zero displacement. At every zero reference coordinate, the displacement is nonnegative.

For a contact put $e=u_i-u_j$ and $r=d_i-d_j$. Its squared triple norm is $e\cdot e=2$. Strict separation gives
$$
2\rho e\cdot r + r\cdot r > 0.
$$
The entries of $r$ sum to zero and have absolute values at most $2D$. Two entries have the same weak sign, so their squares sum to at most the square of the remaining entry. Thus $r\cdot r\le 8D^2$. Choose the integer triple $c$ by rounding $10000e$. Allowing error one per coordinate gives
$$
c\cdot r>-(40000D/\rho+6)D\ \ge -1000D
$$
because $\rho>69000$ and $D\le1700$. This bound includes the quadratic error for every placement in the indicated neighborhood.

Eliminate the third displacement coordinate by the sum relation and omit the fixed corners. Write $x$ for the remaining variables. The rows $a_j$ are the rounded contact forms and the active wall forms. They satisfy $a_j x\ge-b_jD$, where $b_j$ is 1000 for contacts and 0 for walls.

For every signed coordinate functional $f$, the file of multipliers supplies nonnegative integers $w_j$. The programs compute
$$
v=10^9 f+\sum_j w_j a_j,\qquad
10^9 f x\le\left(\|v\|_1+\sum_j w_j b_j\right)D.
$$
This allows residual error in the proposed integer combination since every entry of $x$ has absolute value at most $D$. The right-hand multiplier is checked to be strictly below $10^9$ in all 246 tests.

| Core | Sites | Contacts | Wall rows | Signed directions | Largest multiplier |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 16 | 26 | 8 | 78 | 946460070 |
| B | 17 | 27 | 9 | 84 | 946450270 |
| C | 17 | 29 | 8 | 84 | 846510656 |

If $D>0$, one of the tested signed coordinates attains $D$, a contradiction. If $D=0$, a contact has distance exactly $\rho$, also impossible. This rules out strict improvement and completes the argument.

## Context and scope

The construction is due to [J. B. M. Melissen and P. C. Schuur, Discrete Mathematics 145 (1995), 333–342](https://doi.org/10.1016/0012-365X(95)90139-C). [Moki and Julio's related search](https://github.com/Hashirama1337s/moki-julio-circle-packing#readme) reports a numerical bound for 17 and discusses the need for local certification. The search and proof here extend our earlier [13-point method](https://github.com/daniel-munro/leaps-in-bounds/pull/493). We make no priority claim. OpenAI Codex developed the argument and the software, using separate verification tasks. These checks do not constitute independent human peer review.
