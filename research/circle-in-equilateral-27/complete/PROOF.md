# Why finitely many checks cover arbitrary centers

The convention is the [Leaps in Bounds packing definition](https://github.com/daniel-munro/leaps-in-bounds/blob/23affb42e8931919f3fd8fb55c8f5c6eae10157e/formal/LeapsInBounds/Statements/CircleInTriangle.lean).
The disks have radius one. Their closed disks must lie in the triangle, and their open interiors must be disjoint.
Tangency is allowed.

## From 27 disks to nine omitted cells

A disk center must stay at least one unit from each side. The three shifted
lines cut out an equilateral triangle whose side is shorter by $2\sqrt3$.
For the construction, take the points of the usual triangular array with
seven rows, at spacing two, and omit one point. The center triangle has
side 12. The theorem `Disk27.upper_twenty_seven` checks an explicit choice
of 27 points, containment and separation.

For the converse, suppose the original triangle has side less than
$12+2\sqrt3$. The center triangle has side less than 12. Its side is
positive because even two disks require distinct centers. Rescale the
triangle to side 6. The original center distances were at least two, so the new
distances are **strictly greater than one**. This strictness is what
allows the later contradiction to use a non-strict upper estimate.

For a rescaled point $p_i$, let $q_{i,0},q_{i,1},q_{i,2}$ be its
barycentric coordinates multiplied by six. They sum to six. Since the
three vertices have pairwise distance six, the squared separation
in these coordinates satisfies

$$
\sum_{a=0}^2(q_{i,a}-q_{j,a})^2=2\lVert p_i-p_j\rVert^2>2.
$$

This explains the threshold in `normalize_packing`.

Cut the side-six triangle along the three families of unit grid lines.
There are 21 upward and 15 downward closed unit triangles. The diameter
of each is one, so two of our centers cannot belong to the same cell.
A point on a boundary can be assigned a cell containing it. Any such
assignment is injective. This leaves 9 omitted cells among 36, hence
$\binom{36}{9}=94\,143\,280$ possible choices. Each assigned point
retains its arbitrary real position inside its cell.

The physical reduction and the boundary arguments are in `DiskCertificates.lean`.
The interface between cell labels and positions is in `Geometry.lean`.

## How a small set of occupied cells can force a contradiction

For each cell $i$, describe a position by three nonnegative barycentric
coordinates $x_{i,0},x_{i,1},x_{i,2}$ summing to one. Unused cells can
be filled with arbitrary valid triples. Certain pairs of occupied cells,
together with strict point separation, imply a strict affine inequality
or a disjunction of such inequalities. These implications are proved in
Lean. The search can choose a useful inequality or case split among
the available ones. Every possible outcome of the chosen split has to
lead to a contradiction.

For example, consider the six cells around the interior grid vertex
$(1,1,4)$. These are cells 1, 21, 6, 26, 7 and 22 in cyclic order in
the first record of `data/Block001.in`. Across each shared edge, two
coordinates have the same unit intervals in both cells. Their differences
have absolute value at most one. If all three differences did, then
their sum being zero would imply that their squared sum is at most two.
Indeed the sum of the positive differences is at most one, as is the
sum of the negative magnitudes, and squaring cannot increase any of
these magnitudes. So the remaining coordinate differs by more than one.

On that axis the coordinate intervals touch at an endpoint. The two
local coordinates measure distances from that endpoint in opposite
directions. Thus the corresponding two local coordinates have sum
greater than one, as proved in `edge_rule`. Adding the six strict
inequalities gives a total greater than six. But each cell contributes
two distinct coordinates, with sum at most one. This is the first
contradiction, with all weights one.

Here is the arithmetic test at a leaf. Write the available strict
inequalities with their positive sides on the left. Add some of them
with positive integer weights. After distributing any constant using
$x_{0,0}+x_{0,1}+x_{0,2}=1$, the weighted result has the form

$$
0 < \sum_{i=0}^{35}\sum_{a=0}^2 c_{i,a}x_{i,a}
\le \sum_{i=0}^{35}\max_{a=0,1,2} c_{i,a}.
$$

It suffices to check that the rightmost integer is at most zero. No
linear optimization software has to be trusted to select the weights.
The search could choose them by any method. Only the exact sum matters.

For efficiency, coefficients of a single inequality are offset by 128
and stored in 108 digits in base $2^{96}$, followed by a digit tracking
the weight. A combined expression of weight $w$ has offset $128w$ in
each coordinate. The checker compares the sum of the 36 maxima against
$36\cdot128w$. The proofs in `Arithmetic.lean` and `Coefficients.lean`
bound carries, justify the digitwise maximum operation, and verify
the numeric test using natural-number arithmetic in the kernel.
Rows of the dictionary are linked to the geometric lemmas through
`Pairs.lean` and `Gates.lean`.

## From weighted sums to a proof of impossibility

Each intermediate proof records two sets. The first gives the cells
required to be occupied. The second gives any inequalities still assumed.
At a split, a branch can discharge the inequality supplied by that
branch. Other requirements are carried upward. At the root, no assumed
inequalities may remain. The conclusion `Blocked s` means that no
realization occupies every cell in the mask $s$. This is a sufficient
obstruction even if further cells are occupied.

The 13,348 source proofs comprise 13,059 from the eight archived files,
198 cycle contradictions and 91 proofs placed in smaller subtriangles.
To check the count, tally the first entry of each row of `records`
over all 47 blocks in the generated `data/manifest.json`. Codes 10 and
11 mark cycles and subtriangles respectively. For the latter, the arithmetic
and geometric proofs are rebuilt directly on the 36-cell board.
`Symmetry.lean` proves a separate transport rule for permutations of the
three axes. The rule checks that the image of the source set is contained
in the claimed target. In total the coverage argument uses 79,335 target
sets. The search does not assume any symmetry of the disk configuration.

## Proving every choice fails

At a search node, let $P$ be the known omissions, $A$ the cells still
available to omit, and $k$ the number of further omissions. Choose a
blocked set $S$ disjoint from $P$. At least one of its members must be
omitted, so the remaining omissions must meet $A\cap S$.

* If the intersection is empty, the choice is impossible.
* With one omission left, several such sets force that single cell to
  lie in their common intersection with $A$. An empty intersection
  closes the case.
* Otherwise, order the candidates in $A\cap S$ and branch on the first
  one omitted. The child records it in $P$ and removes it and all earlier
  candidates from $A$. Later candidates may still be omitted.

Lean verifies the child states and that the branch list includes every
possible first hit. It checks 919 empty-intersection closures, 356,268
one-omission closures and 109,093 branch nodes. The resulting root is
`Lost 0 (2^36 - 1) 9`, where `Lost` means that no valid model has the
specified omissions. Finally `K27.byPartition` applies that root to
the hypothetical packing.

The conclusion concerns the optimal side length for 27 disks. Uniqueness
at equality and the general conjecture remain separate questions.
The formal proof is independent of the
[Python audit](https://github.com/seshat1789/leaps-in-bounds/tree/aaa5bae97a3aa27da407b861bc3592623ceff25b/research/circle-in-equilateral-27/audit).

Prepared by OpenAI Codex with separate geometry and verification reviews.
