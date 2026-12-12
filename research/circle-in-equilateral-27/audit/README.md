# A second checker for the 27-disk certificate

This directory provides an independent implementation of the mathematical
checks for the [27-disk argument](https://github.com/seshat1789/leaps-in-bounds/tree/24a27e82e52a3c3c55a455607dc6992a19777d8b/research/circle-in-equilateral-27). It takes only the
eight compressed data files as input. The original solver and the two
original verification programs are unnecessary for this check.

## Run

Download and extract [the certificate archive](https://github.com/seshat1789/leaps-in-bounds/releases/download/triangle-27-v1/triangle-27-certificate.zip).
From this directory, pass the path to the folder containing the eight
`certificate-*.jsonl.xz` files. Python 3.10 or later suffices.

```text
python recheck.py /path/to/extracted/folder --omit-check
```

Archive SHA-256 `793179422597dfdbbc6c1ef405d5a315a5eb48db250c360a8412179422555d90`.

The complete proof gives 113,616 distinct forbidden sets of cells and
**no uncovered selection**. The optional second count drops the last
tree in the last file. Exactly three choices escape the reduced proof.
One such choice omits cells 23, 24, 26, 27, 29, 30, 31, 32 and 33 up to
permuting the three axes. These are gaps in the reduced proof, with
no implication that a packing is feasible. The final tree closes them.

## What is checked

* **Geometric tests.** For a pair of cells take the nine differences of
  their corners. Every difference of points in the cells belongs to
  the convex hull of these differences, since the products of the two
  sets of barycentric weights express it as a convex combination.
  Conversely each convex combination is attainable by taking its two
  marginal distributions. To test a disjunction, intersect this polygon
  with the weak negation of each alternative. Intersections retain the
  vertices on the required side and add every chord crossing the
  boundary. This includes every edge intersection and adds only points
  within the cut. Convexity makes checking the squared norm at the
  resulting vertices sufficient. Coordinates are exact fractions.
* **Comparison cycles.** For weight comparisons append the sum of the
  two tested weights as an extra coordinate of each corner pair. Cut
  this lifted convex hull once at weight sum one. Derive the available
  inequalities in both directions this way. In a directed graph on
  weights and their complements, a cycle must contain a strict arc
  because the weak arcs only go from a weight to a complement.
* **Tree leaves.** Evaluate each integer affine term at the three
  physical vertices of each involved cell. Take the first as origin
  and keep two differences. A weighted sum of these affine terms has
  an exact maximum obtained by adding the largest of the three local
  values at each cell. At every use of a leaf verify that each term
  either occurs on the path or is a valid single-test implication.
* **All selections.** Translate the signed support coordinates to
  componentwise minimum zero and enumerate the nonnegative translations
  giving the required coordinate sum. Apply all six permutations.
  Divide the 36 labels into fixed halves. For each half of a nine-cell
  omission, a bit vector indicates which forbidden supports avoid it.
  The two vectors have a nonempty intersection exactly when a whole
  forbidden support survives. The ten splits of nine omissions between
  the halves cover all 94,143,280 choices. A first pass using just the
  shortest supports saves time before testing the entire collection.

## Cross-checks

With the two original scripts also present in the extracted folder,
run the following optional test from this directory.

```text
python challenge.py /path/to/extracted/folder
```

It creates temporary copies of a small proof fragment. Both checkers
must accept the original fragment and reject all 15 modified examples,
including false geometric implications, an incomplete split, swapped
paths, and invalid integer multipliers. This test imports the original
checker for comparison. The main replay does not.

OpenAI Codex prepared the audit. Separate agents implemented the tree
and coverage routines from the data specification. This is a second
machine check of the same proof data. Peer review and complete Lean
formalization are still outstanding.
