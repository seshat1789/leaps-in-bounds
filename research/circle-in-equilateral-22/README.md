# An exact realization and local isolation of a 22-disk packing

Graham and Lubachevsky give a packing labeled **t22a** in
[Figure 3.1 of their 1995 paper](https://mathweb.ucsd.edu/~ronspubs/95_01_equilateral.pdf#page=8).
They identify sites 3 and 5 as movable disks and explain the pattern of
cages in Section 5. We solve the marked contact equations, check the
coordinates, describe all allowed positions for those two sites and
certify a neighborhood in which the other twenty sites cannot move.

**The construction gives an upper bound.** For disks of radius one the
outer equilateral triangle has side

$$8+\frac{44\sqrt3+4\sqrt{33}}{15}=14.6125657412788477\ldots.$$

For points at minimum distance one the triangle of centers has side
$L=4+(7+2\sqrt{11})/(5\sqrt3)$. Its reciprocal agrees with the separation
printed in the paper. We make no priority claim for the radical expression.
Global optimality is unresolved by this work.

## What the local result excludes

Use unit separation, horizontal base with fixed midpoint, upward apex,
and the labeled frame of twenty centers from the figure. Suppose a second
feasible placement in a triangle of side at most $L$ displaces each of
the forty Cartesian frame coordinates by **at most 1/20**. Then every
frame coordinate is unchanged. The apex rules out a smaller side. The
argument permits asymmetric movements and opening any contacts.

The two loose disks have no displacement restriction. With the frame
fixed they must occupy opposite cages, and the choices in those cages
are independent. Other packings outside the certified neighborhood may
exist. The radius is sufficient and has not been optimized.

## From cells to a unique frame

The [six-grid argument](grid.md) removes the displacement hypothesis for a
specific class of packings. Subdivide the triangle of centers into 36
equilateral cells. If 20 specified cells are occupied, all twenty frame
sites are forced, up to a symmetry of the board. The other two cells and
the two closed cages follow. No tangencies or symmetry are required as
input. The proof includes all choices of the other two occupied cells.

Run `python -B verify_grid.py` and `python -B mutate_grid.py` for the
[grid receipt](grid-receipt.json) and rejection tests. The proof uses
the local radius below and the [exact cage labels](grid-cages.md).

## Replay

From this directory run `python -B replay.py` with Python 3.11 or newer.
It uses only the standard library. The [saved receipt](replay.json) includes
the complete boundary contact table and six deliberate certificate errors.
For the local radius alone run `python -B verify_dual.py weights.json`.
These two files suffice for that calculation. The checker derives the
active rows from exact coordinates in the basis $1,\sqrt3,\sqrt{11},\sqrt{33}$,
tests all 204 signed directions, and obtains strict contraction after
33 sweeps. It uses no numerical optimizer.

| Question | Argument | Independent calculation |
| --- | --- | --- |
| Which contacts are prescribed? | [Figure transcription](contacts.md) | [Scalar reconstruction](frame.py) checks 231 pairs and 66 wall distances. |
| Why does the construction work? | [Coordinates](derivation.md) and [forced symmetry of the ordered frame](rigidity.md) | [Lean proof](formal/CircleInTriangleTwentyTwo.lean) for the actual closed disks |
| Where can the loose centers go? | [Board exhaustion and three arcs per cage](cages.md) | [Exact checks over the full arcs](boundary.py) and [contact strata](strata.md) |
| What if contacts open? | [Positive forces](local.md) and [a first explicit bound](stress.md) | [Stress check](stress.py) and [exact matrix comparison](link.py) |
| How does the radius reach 1/20? | [Signed displacement refinement](refine.md) | [Frozen integer weights](weights.json) and [standalone checker](verify_dual.py) |

For a fresh search for weights, `python -B refine.py candidate.json` uses
[radius.py](radius.py) to suggest multipliers. Floating-point pivoting
can affect the candidate. Run `python -B verify_dual.py candidate.json`
to check it exactly.

## Lean replay of feasibility

The independent Lean proof concerns only the upper bound. In a built
[Leaps in Bounds checkout at the checked revision](https://github.com/daniel-munro/leaps-in-bounds/tree/23affb42e8931919f3fd8fb55c8f5c6eae10157e),
copy [the source](formal/CircleInTriangleTwentyTwo.lean) into
`formal/LeapsInBounds/Proofs/` and [the expected statement](formal/expected.json)
into `formal/expected22.json`. From the checkout's `formal` directory run

```sh
lake build LeapsInBounds.Proofs.CircleInTriangleTwentyTwo
lake env lean -j1 --run ../scripts/check_lean.lean expected22.json
```

The [checker receipt](formal/receipt.json) records an empty error object
and the exact source digests. The theorem covers all pair distances and
closed-disk containment in the outer triangle. The classification and
local isolation arguments are separate.

OpenAI Codex prepared and reviewed these calculations with independent
research and verification agents. The construction is due to Graham and
Lubachevsky.
