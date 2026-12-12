# Twenty-seven unit disks in an equilateral triangle

**The smallest side length is $12+2\sqrt3$.** This is a computer-assisted
proof for arbitrary center positions. It settles the instance with 27
disks of the Erdős–Oler conjecture, which asks about deleting one disk
from a triangular number of disks. It does not classify equality cases
or prove the conjecture for all sizes.

[Graham and Lubachevsky, §2](https://arxiv.org/pdf/math/0406252#page=3)
reported numerical tests of 27 disks consistent with the conjecture.
[Payan (1997)](https://doi.org/10.1016/S0012-365X(96)00201-4)
proved the fourteen-disk case and stated that his method extends to
twenty. The proof here uses a different finite certificate. We make
no priority claim.

## Replay

[Download the proof archive](https://github.com/seshat1789/leaps-in-bounds/releases/download/triangle-27-v1/triangle-27-certificate.zip) (96.6 MB).
Its SHA-256 digest is
`793179422597dfdbbc6c1ef405d5a315a5eb48db250c360a8412179422555d90`.
Extract the archive into one directory and run the following command
there with Python 3.10 or later. Only the standard library is needed.

```text
python verify.py
```

Keep both Python files and all eight compressed certificate files
together. The checker reads the XZ files directly. The data occupy
96,526,692 bytes. `SHA256SUMS` gives the digests of the checker and
the data. The expected last two lines are

```text
Uncovered (0, None)
All 27-cell selections excluded.
```

| Quantity | Count |
| --- | ---: |
| Nine omitted labels from 36 | 94,143,280 |
| Comparison cycle supports supplied | 1,402 |
| Side-five proof trees | 94 |
| Side-six proof trees | 18,540 |
| Internal branch nodes | 4,715,764 |
| Leaf occurrences | 4,739,298 |
| Distinct leaves counted separately within each tree | 1,896,946 |
| Forbidden supports after applying symmetries and translations | 113,616 |
| Uncovered choices of omitted labels | 0 |

The proof divides into two tasks. First check small obstructions
involving subsets of cells. Then show that every selection of 27 cells
contains at least one of them. The program also checks the matching
construction at equality.

## Normalization and labels

Let $S$ be the original side length. All the centers are in a parallel
equilateral triangle of side $S-2\sqrt3$, obtained by offsetting each
side inwards by one. This follows from the equilateral triangle's
inradius formula $S/(2\sqrt3)$. For 27 distinct centers this inner
triangle necessarily has positive side length.

Halve all lengths, so the centers are separated by at least one.
If $S<12+2\sqrt3$, scaling the center triangle up to side six
makes every separation strictly greater than one. In a triangle of
side six, write a point as a nonnegative barycentric triple $p$ of
sum six. Take basis vectors $(1,0)$ and $(1/2,\sqrt3/2)$ from one
corner and use $p_0,p_1$ as coefficients. For $d=p-q$, we have

$$
d_0+d_1+d_2=0,\qquad
\operatorname{dist}(p,q)^2=d_0^2+d_0d_1+d_1^2
=\tfrac12\sum_t d_t^2.
$$

It therefore suffices to rule out 27 such points with
$\sum_t d_t^2>2$ for every pair. Conversely, when the triangle of
centers has side six in the halved scale, the 28 integer triples
give mutual distances at least one. Omit a corner and double the
lengths to get the matching construction.

For a board of side $k$ use the nonnegative integer labels of sum
$k-1$ (upright), followed by those of sum $k-2$ (inverted), in
lexicographic order within each group. Start the indices at zero.
Label $u$ denotes the region $u_i\le p_i\le u_i+1$ for each of the
three coordinates. Each point has a label. The fractional parts sum
to an integer from zero to two. Use the floors if the sum is one
or two. At a lattice vertex subtract one from a positive coordinate
of the point to obtain an upright label. Choices on boundaries are
immaterial.

Within an upright cell use weights $m$ such that $p=u+m$.
In an inverted cell use $p=u+(1,1,1)-m$. In both cases the weights
are nonnegative with sum one. Two points in the same cell have
squared coordinate distance at most two, by convexity and the nine
pairs of vertices of two unit simplices. Thus a counterexample must
use 27 distinct labels of the 36 available, omitting nine.

## Local inequalities

All the tests are affine functions of the weights, required to be
strictly positive. For a pair of labels $i,j$, let $d=p_i-p_j$.

| Test | Expression |
| --- | --- |
| axis $i,j,t$ | $d_t-1$ |
| cut $i,j,t,s$ | $4d_t+d_s-4$ |
| sharp $i,j,t,s$ | $15d_t+4d_s-15$ |
| turn $i,j,t,s$ | $1-m_{it}-m_{js}$ |

For example, if the upright and inverted labels across a shared side
differ by $e_t$, the two coordinates other than $t$ differ by at most
one. Some coordinate difference must have magnitude greater than one,
since the three differences sum to zero and their squared norm exceeds
two. Coordinate $t$ therefore gives $m_{it}+m_{jt}>1$.

The cut and sharp tests give alternatives for a pair. Choose the
orientation so the largest absolute coordinate difference is positive
and write the three differences in some order as $(T,-a,a-T)$,
$0\le a\le T/2$. If $15T-4a\le15$, the pair $(T,a)$ belongs to
the triangle with vertices $(0,0),(1,0),(15/13,15/26)$. The convex
function $2(T^2-Ta+a^2)$ takes values $0,2,675/338$ there. Thus
$15T-4a>15$, which also implies $4T-a>4$.

The checker establishes the validity of **each actual disjunction**
directly, including single tests used as unconditional rules. Eliminate
the third weight at each label. Intersect the product of the two unit
simplices with the weak negations of all the alternatives. This bounded
polytope has four variables. At every vertex, four linearly independent
constraints are tight. Otherwise a nonzero vector annihilating the
tight constraints would allow a short segment through the vertex.
This applies also to lower-dimensional polytopes. The checker solves
all quadruples of independent tight equations using integer elimination.
At each feasible vertex it verifies that the squared coordinate distance
is at most two. The same holds throughout the polytope by convexity.
An empty intersection needs no separate treatment.

## Excluding supports

A support is a set of labels that cannot all be occupied. Two kinds
of proofs establish this.

1. **Comparison cycles.** A shared side gives $A+B>1$ for two weights.
   A turn gives $A+C<1$. Distinct weights of one simplex also satisfy
   $A+C\le1$. Either upper bound implies $C<B$. Keep an edge only when
   all the labels used in its derivation belong to the support.
   A directed cycle gives a contradiction.
2. **Trees.** At each internal node at least one of the tested
   alternatives must hold by the four-variable calculation above.
   A leaf uses a positive integer combination of strict inequalities
   available on its path or valid throughout the support. Write the sum as
   $C+\sum_{i,t}a_{it}m_{it}$. Its maximum over the independent weight
   simplices is $C+\sum_i\max_t a_{it}$. The checker confirms that
   this integer is at most zero. Hence the leaf is impossible.
   If a leaf is reused, the checker verifies its assumptions afresh
   at every occurrence.

The checker also uses smaller supports from the
[twenty-center calculation](https://github.com/seshat1789/leaps-in-bounds/tree/f307ba00694493e4867fd2edbd4839ad23ada57d/research/circle-in-equilateral-20).
All the necessary trees are included here and verified from scratch.
Each support is copied into the side-six grid in every way obtained
by permuting axes and translating by integers, optionally after
reversing all three signs. For the negative sign, the label map
$u\mapsto w-u$ corresponds to $p\mapsto w+(1,1,1)-p$ and swaps
upright and inverted cells. In either orientation the map preserves
squared coordinate distances. Only copies landing entirely on valid
labels are retained.

Finally, nine omitted labels must meet every forbidden support.
The checker counts such choices. At any step select an unhit support
and order its available labels. Branch according to the first of
these labels omitted. Earlier labels are then occupied, which makes the
branches disjoint. With every support hit, count all completions by a
binomial coefficient. With no available label in an unhit support,
the branch contributes zero. This covers all $\binom{36}{9}=94{,}143{,}280$
possibilities, including asymmetric configurations.

## Certificate format

Each `certificate-*.jsonl.xz` file is plain JSON Lines compressed
with XZ. The first line holds 1,402 cycle supports as integer bitmaps.
Bit $i$ denotes cell $i$. The same cycle list appears in each file
so each part is self-contained for local geometric checks.
The final coverage check uses all eight files. Subsequent lines have the form

```text
[k, support, new_terms, new_splits, leaves, tree]
```

All array indices start at zero. Each file starts with empty term and
split tables. Before reading a tree, append its new terms and then its
new splits to those tables. A term is one of the four tests above with
the name followed by the cell indices and the weight indices. A split
is a list of term indices for a single pair. The checker validates
each term on the board of the current proof, including terms defined
in earlier records. The support is a sorted list of active labels.

The leaf table belongs to a single tree. In each row the first half
lists term indices and the second half their positive integer weights,
in matching order. A tree is either an index into that leaf table or
a list beginning with a split index and followed by one subtree per
alternative in order. A leaf need only use a subset of the branch
conditions on its path.

## How the evidence was found

A graph search found the comparison cycles. The search for trees
maximized a common slack in a linear program, branching on failed
disjunctions. The initial runs used HiGHS through SciPy. A specialized
single-threaded dual simplex solver accelerated later runs. Numerical
multipliers suggested integer combinations that could exclude entire
branches. Supports extracted from the proofs further reduced the
number of trees needed.

The verifier uses only the supplied JSON data, the two Python files,
and the Python standard library. The geometric checker and the final
counting procedure were written separately from the numerical search.
No floating-point results, solver status codes or precomputed lists
of surviving configurations enter the verification.

OpenAI Codex derived the argument, searched for certificates and
prepared the verification code. This is a computer-assisted proof
with an exact integer checker. It has not been formalized in Lean.
