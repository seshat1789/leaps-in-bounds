# Twenty unit disks in an equilateral triangle

The smallest side length is $10+2\sqrt3$. [Payan (1997)](https://doi.org/10.1016/S0012-365X(96)00201-4)
had already indicated that his method for fourteen disks extended
to twenty. Here both directions have Lean proofs using the
[Leaps in Bounds packing definition](https://github.com/daniel-munro/leaps-in-bounds/blob/c933f2a8d8eeacc8bd5b7a03ffaa865ef402f826/formal/LeapsInBounds/Statements/CircleInTriangle.lean).
The disks are closed, their interiors are disjoint, and the centers
may be arbitrary real points.

* `Disk27.upper_twenty` constructs a packing by removing a corner
  disk from the six-row triangular packing of 21 disks.
* `T20.lower_twenty` proves that every admissible triangle has side
  at least $10+2\sqrt3$.

The lower bound has no certificate premises. The kernel checks the
case splits, integer arithmetic and coverage. The generators and the
[standalone Python proof](https://github.com/seshat1789/leaps-in-bounds/tree/f307ba00694493e4867fd2edbd4839ad23ada57d/research/circle-in-equilateral-20) are optional for checking the Lean files.
This result concerns twenty disks. It makes no claim about uniqueness,
priority or the general Erdős–Oler conjecture.

## Replay the Lean proofs

Start with the [Leaps in Bounds source at c933f2a](https://github.com/daniel-munro/leaps-in-bounds/tree/c933f2a8d8eeacc8bd5b7a03ffaa865ef402f826/formal)
and its pinned dependencies, using Lean 4.36.0. Copy
[DiskCertificates.lean](https://github.com/seshat1789/leaps-in-bounds/blob/35f70ec016df6cd7d19e11a51688e55e1b197377/research/circle-in-equilateral-27/formal/DiskCertificates.lean),
[Triangle20.lean](Triangle20.lean) and
[Triangle20Proof.lean](Triangle20Proof.lean) into
`formal/LeapsInBounds/Proofs/`. Copy [expected.json](expected.json)
into `formal/`. Run the following in `formal/`.

```text
lake build LeapsInBounds.Proofs.CircleInTriangleBasic
lake env lean -j1 -o .lake/build/lib/lean/LeapsInBounds/Proofs/DiskCertificates.olean LeapsInBounds/Proofs/DiskCertificates.lean
lake env lean -j1 -o .lake/build/lib/lean/LeapsInBounds/Proofs/Triangle20.olean LeapsInBounds/Proofs/Triangle20.lean
lake env lean -j1 -o .lake/build/lib/lean/LeapsInBounds/Proofs/Triangle20Proof.olean LeapsInBounds/Proofs/Triangle20Proof.lean
lake env lean -j1 --run ../scripts/check_lean.lean expected.json
```

The generated proof file is about 3.5 MB. Allow several minutes for
the last two steps. The expected final output is `{}`. The
[repository checker](https://github.com/daniel-munro/leaps-in-bounds/blob/c933f2a8d8eeacc8bd5b7a03ffaa865ef402f826/scripts/check_lean.lean)
constructs both expected types directly from the trusted statement,
replays every declaration in the proof modules through the kernel and
checks the transitive axiom dependencies. The permitted axioms are
propositional extensionality, classical choice and quotient soundness.
The test IDs are local to this research package. See
[receipt.json](receipt.json) for the recorded replay.

## How the proof works

1. A strictly smaller packing would scale to twenty points in a
   triangle of side five with distances strictly greater than one.
   Each point belongs to one of 25 triangular cells of diameter one.
   Boundary points can use any valid cell. Thus exactly five labels
   would be absent. The three barycentric weights within each cell
   retain the full continuous position of its point.
2. For adjacent cells, the distance condition implies strict linear
   inequalities or a choice between two such inequalities. A leaf
   proves a contradiction by taking a positive integer combination
   of valid inequalities. Weak inequalities come from nonnegativity
   and the unit sum of a point's weights. At least one summand is
   strict. All coefficients of the sum cancel.
3. For an efficient check, slot zero denotes the constant one and
   the remaining 75 slots denote the individual weights. Store the
   left and right coefficient vectors as natural numbers in base
   $2^{32}$. Each addition and multiplication has a proved bound on
   the size of every digit. The final bound rules out carries, so a
   single equality certifies cancellation in every slot.
4. The proof uses 1,221 distinct cancellations in 42 representative
   obstructions. Coordinate permutations give 204 supports used in
   the coverage argument. Every support would have to contain an
   absent cell. Starting from no known omissions, take one such
   support disjoint from the known omissions and branch on which
   of its cells is absent. Once five omissions are known, another
   disjoint support is impossible. The 6,143 partial sets in this
   argument cover all $\binom{25}{5}=53,130$ choices.

## Optional regeneration

With Python 3.10 or later, keep [assemble.py](assemble.py),
[generate.py](generate.py) and [loops.json](loops.json) together and
place [certificate.json.gz](../certificate.json.gz) one directory above
them. Run `python assemble.py` to recreate `Triangle20Proof.lean`.
The small loop list encodes additional contradictions as integer sums.
All inputs to the generator are untrusted. [SHA256SUMS](SHA256SUMS)
records the source and input digests.

OpenAI Codex derived, implemented and checked this proof, with
separate review tasks for the geometric and arithmetic arguments.
