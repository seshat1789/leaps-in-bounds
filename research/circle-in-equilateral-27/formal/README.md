# Lean results for the 20- and 27-disk cases

[The 27-disk proof and data](https://github.com/seshat1789/leaps-in-bounds/tree/24a27e82e52a3c3c55a455607dc6992a19777d8b/research/circle-in-equilateral-27) have two independently
implemented Python checkers. This directory also formalizes the
geometric reductions and the soundness of the main proof steps in
Lean. **The two upper bounds are unconditional. The two lower bounds
still have explicit premises in Lean.**

## What the kernel verifies

* `Disk27.upper_twenty` and `Disk27.upper_twenty_seven` give actual
  packings for side lengths $10+2\sqrt3$ and $12+2\sqrt3$. They prove
  containment of each closed unit disk and disjointness of interiors
  using the Leaps in Bounds definitions.
* `normalize_packing`, `exists_valid_cell` and `same_cell_bound`
  turn a strictly smaller packing into distinct labeled cells,
  including points on cell boundaries. `mem_grid` and `grid_sizes`
  check the label enumeration.
* `separation_branches` gives the axis, cut and sharp alternatives
  for a common orientation. `shared_edge_two_cuts` and `two_cuts`
  handle the two-alternative cases. The three turn inequalities and
  the strict sum across a shared side are also proved.
* `dual_contradiction` proves that the integer column bounds suffice
  to refute a weighted family of strict affine inequalities.
  `ExclusionTree.sound` and `forbidden_of_tree` combine leaf
  contradictions with exhaustive local disjunctions.
* `forbidden_image` justifies permutation, translation and reflection.
  `CoverProof.sound` proves the coverage rule that branches on a
  lowest-ranked omitted member of an unhit support.
* `lower_twenty_of_cover` and `lower_twenty_seven_of_cover` derive the
  desired lower bounds given an exhaustive family of forbidden sets.

The last step still requires concrete Lean proofs that the family
covers every selection and excludes each support. This includes
connecting all the encoded disjunctions to their geometric lemmas
and proving the numerical conditions for the actual trees.
The [original checker](https://github.com/seshat1789/leaps-in-bounds/blob/24a27e82e52a3c3c55a455607dc6992a19777d8b/research/circle-in-equilateral-27/verify.py)
and the [independent replay](https://github.com/seshat1789/leaps-in-bounds/tree/aaa5bae97a3aa27da407b861bc3592623ceff25b/research/circle-in-equilateral-27/audit)
perform the finite computation outside Lean.

## Reproduce

Use the [Leaps in Bounds source at c933f2a](https://github.com/daniel-munro/leaps-in-bounds/tree/c933f2a8d8eeacc8bd5b7a03ffaa865ef402f826/formal)
with Lean 4.36.0 and its pinned mathlib. Put `DiskCertificates.lean`
in `formal/LeapsInBounds/Proofs/` and `expected.json` in `formal/`.
From the `formal` directory, with the project dependencies available, run

```text
lake build LeapsInBounds.Proofs.CircleInTriangleBasic
lake env lean -j1 -o .lake/build/lib/lean/LeapsInBounds/Proofs/DiskCertificates.olean LeapsInBounds/Proofs/DiskCertificates.lean
lake env lean -j1 --run ../scripts/check_lean.lean expected.json
```

The first Lean invocation after the build prints the axiom reports in
`axioms.txt`. Only the standard axioms of propositional extensionality,
classical choice and quotient soundness occur. The last command checks
the two upper-bound statements and replays all declarations in the proof
modules through the kernel. A successful result is `{}`.

The identifiers in `expected.json` are local regression-test names.
These two sizes are outside the current catalogue range. OpenAI Codex
prepared and checked the Lean source.
