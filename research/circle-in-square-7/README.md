# Seven unit disks in a square

This script reproduces the eight interval arguments for the lower bound
`4 + √3`. It needs Python 3.10 or later and only the standard library.
Run `python generate.py` from a fresh copy of this directory. The output
goes to `cases/Case0.lean` through `cases/Case7.lean` and `generated.json`.
For each case, the JSON counts visited nodes, retained splits, applications
of `gap_step`, and bytes. Compare the files with their namesakes under
`formal/LeapsInBounds/Proofs/C7/` in the Leaps in Bounds submission.

The script is optional. Every split, comparison and integer rounding
inequality is checked by Lean as part of the proof. Neither Python nor
the JSON output is needed to verify the certificate.

## Coordinates and orders

Scale the square of centers to side 2 + √3, so a hypothetical improvement
requires strict separation by more than two. One coordinate unit is
10,000 ticks. After reflection, the bottom-left quadrant contains center
6. The bottom-right, top-left and top-right quadrants contain pairs
(0,1), (2,3) and (4,5), ordered by horizontal coordinate. Bit j of the
case index records whether pair j is in decreasing vertical order.

A bound D on one coordinate difference implies that the magnitude of the
other exceeds the integer square root of 20000² − D². If its sign follows
from the current intervals, propagate the resulting one-sided bounds.
When propagation stalls, split an interval. A leaf either has incompatible
bounds or supplies the coordinate hypotheses of `core_impossible`.
That separate lemma uses eight contact distances among six centers.

The known optimum is recorded by Nurmela and Östergård (1999),
[More Optimal Packings of Equal Circles in a Square](https://doi.org/10.1007/PL00009472).
OpenAI Codex derived and formalized this argument and wrote the generator.
