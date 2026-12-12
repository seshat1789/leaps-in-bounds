# Twenty unit disks in an equilateral triangle

**The smallest side length is $10+2\sqrt{3}$.** Here is an exact
computer-assisted proof for arbitrary centers. It proves the twenty-disk
case of the Erdős–Oler conjecture. The classification of packings at
equality and the general conjecture remain outside the scope of this proof.

[Charles Payan (1997)](https://doi.org/10.1016/S0012-365X(96)00201-4)
proved the fourteen-disk case and stated that his argument extends to
twenty. The purpose of this note is to supply an independently replayable
certificate for twenty. We make no priority claim.

## Replay

Put `verify.py` and `certificate.json.gz` together and run

```text
python verify.py
```

The checker needs only Python 3.10 or later and the standard library.
It uses exact integers. Its only input is the compressed certificate.
It also checks an explicit twenty-center construction. The expected
counts are

| Check | Count |
| --- | ---: |
| Five omitted labels among 25 | 53,130 |
| Excluded by cycles of strict comparisons | 52,599 |
| Remaining label sets | 531 |
| Remaining orbits under the six permutations of the coordinates | 94 |
| Branch points across all trees | 2,555 |
| Contradictions at leaves | 2,649 |

The SHA-256 digest of the uncompressed JSON is
`8baada9a2cbb12c60e41db462db36d4305dc32d476ced0b91d29753ddc34fc7b`.
The final section describes the optional search. The checker uses
neither its code nor its numerical routines.

## From disks to triples

For an enclosing triangle of side $S$, the centers are in the inward
parallel triangle of side $L=S-2\sqrt{3}$. A packing with twenty
centers requires $L>0$. Let $p=(p_0,p_1,p_2)$ be the distances from a
center to the three sides of the inward triangle, divided by its height
and multiplied by five. Then $p_i\ge 0$ and $\sum p_i=5$. These are
barycentric coordinates scaled by five, so all such triples occur.

For centers a physical distance $D$ apart, let $d=p-q$. The three
inward unit normals are separated by 120 degrees. The sum of squares
of the projections of a vector onto them is $3/2$ times its squared
length. Scaling by five divided by the height $\sqrt{3}L/2$ gives

$$
\sum_i d_i=0,\qquad \sum_i d_i^2=\frac{50D^2}{L^2}.
$$

If $L<10$, then $D\ge 2$ gives $\sum d_i^2>2$ for every pair.
We will exclude such a set of twenty triples.

Conversely, at $L=10$ take the 21 nonnegative integer triples of sum
five and omit $(0,0,5)$. Any two distinct ones differ in at least
two coordinates, giving $\sum d_i^2\ge 2$. The remaining twenty
centers therefore give a packing.

## Twenty-five cells

A label $u$ is a nonnegative integer triple summing to four or three.
Its cell consists of points with $u_i\le p_i\le u_i+1$ for each $i$.
The sum-four labels come first, followed by the sum-three labels.
Within either group the order is lexicographic starting at index zero.

Take coordinatewise floors. If the point is integral, reduce one
positive coordinate of its label by one. Otherwise the three fractional
parts sum to one or two, giving one of the stated labels. This assigns
every point a containing cell, including points on dividing lines.

In a sum-four cell write $p=u+m$ and call the cell upright. In a
sum-three cell write $p=u+(1,1,1)-m$ and call it inverted. In both
cases $m$ belongs to the unit simplex, so its entries are nonnegative
and sum to one. We call them the weights at $u$.

Within one cell the maximum squared distance between triples is two,
attained between two simplex vertices. Thus a strict improvement must
use twenty distinct labels. There are exactly five omitted labels.

## Comparisons

For two occupied labels write $m,n$ for their weights and $d=p-q$.
Some $|d_t|$ must exceed one. Indeed, after orienting the pair so its
largest absolute difference is positive, the three differences can be
written as $(T,-a,a-T)$ in some order with $0\le a\le T/2$. Their
squared sum is at most $2T^2$.

The following strict inequalities follow from this observation. Let
$e_t$ denote a coordinate unit vector.

* **Shared side.** If $u$ is upright, $v$ inverted and $u-v=e_t$,
  only coordinate $t$ can separate the two points. Thus $m_t+n_t>1$.
* **Turn.** If $u-v=e_a-e_b$ and both labels are upright, separation
  requires $m_a>n_a$ or $n_b>m_b$. Either gives $m_b+n_a<1$.
  If both are inverted, the analogous bound is $m_a+n_b<1$.
* **Opposite orientations.** If $u-v=e_a+e_b-e_c$ with $u$ upright
  and $v$ inverted, the differences in that order are
  $(m_a+n_a,m_b+n_b,m_c+n_c-2)$. If $m_c+n_c\ge1$, none can have
  magnitude greater than one. Hence $m_c+n_c<1$.

Two different weights at a single cell also sum to at most one.
Whenever $A+B>1$ and $A+C\le1$, we obtain $C<B$. Build a directed
graph of these comparisons, including an edge only when all its
participating cells are occupied. Any directed cycle is impossible.
The checker enumerates all choices of five omitted labels up to a
simultaneous permutation of coordinates. It eliminates 52,599 choices
by these cycles, leaving 531 choices in 94 orbits.

## The remaining cases

The certificate contains one proof tree for each remaining orbit.
At a branch point, the two labels differ by at most one in every
coordinate. Consider both orientations of the pair. For each
coordinate $t$ in which the oriented label difference equals one,
an **axis** branch tests $d_t>1$. At least one of these alternatives
holds.

A **cut** branch instead tests all alternatives

$$
4d_t+d_s>4,\qquad s\ne t
$$

for those same oriented axes. To see why at least one must hold,
write the differences as $(T,-a,a-T)$ as above. If $4T-a\le4$,
the possible $(T,a)$ lie in the triangle with vertices $(0,0)$,
$(1,0)$ and $(8/7,4/7)$. The convex function
$2(T^2-Ta+a^2)$ takes values $0,2,96/49$ at those vertices,
contradicting strict separation. Thus we can choose $d_t=T>1$
and $d_s=-a$. The label difference along $t$ is necessarily one.

The checker also verifies the geometric rules directly. For a pair of
cells it eliminates the third weight at each, leaving four variables.
It intersects their two simplices with the negations of the proposed
alternatives. This is a bounded polytope. At each vertex four independent
constraints are tight, even if the polytope has lower dimension.
The checker enumerates those intersections by integer elimination and
checks the squared distance at every feasible vertex. Convexity bounds
it by two on the whole polytope. An empty polytope needs no exception.

At each leaf, the certificate gives a positive integer combination of
strict inequalities already proved or selected along the branch. Their
sum must be strictly positive. Write it as

$$
C + \sum_u\sum_t a_{ut}m_{ut}.
$$

Its maximum over the independent weight simplices is
$C+\sum_u\max_t a_{ut}$. The checker verifies that this integer is
at most zero. This disproves every leaf, hence every tree.

## Data and reproduction

The JSON contains pairs of omitted-label lists and proof trees. A node
has arrays `split` and `cases` in corresponding order. A leaf is a list of
terms with a final positive integer multiplier appended to each. In the
following expressions $d$ is the difference of the triples in cells $i,j$.

| Term | Expression required to be positive |
| --- | --- |
| `["axis",i,j,t]` | $d_t-1$ |
| `["cut",i,j,t,s]` | $4d_t+d_s-4$ |
| `["turn",i,j,a,b]` | $1-m_{ia}-m_{jb}$ |

The optional `search.py` reconstructs the trees using NumPy and the
HiGHS linear programming solver through SciPy. It maximizes the minimum
slack and branches on violated disjunctions. The solver's dual
multipliers suggest rational coefficients, which are scaled to integers
and checked exactly. The search used NumPy 2.5.5 and SciPy 1.18.1.
Different solver versions may find different valid certificates.

```text
python search.py
python verify.py regenerated.json.gz
```

OpenAI Codex derived the argument, implemented the search and prepared
the verification code. The exact checker was written independently of
the search implementation. This is a computer-assisted mathematical
proof with a Python checker. It has not been formally verified in Lean.
