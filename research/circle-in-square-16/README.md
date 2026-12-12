# Packing sixteen unit disks in a square

These two Python scripts reproduce the generated portions of the Lean proof
of the sharp lower bound 8. G. Wengerodt first proved the bound in *Die
dichteste Packung von 16 Kreisen in einem Quadrat*, Beiträge zur Algebra
und Geometrie 16 (1983), 173–190. See the [Leaps in Bounds catalogue](https://leapsinbounds.org/constants/circle-in-square-16/).

Use Python 3.10 or later with only the standard library, in a fresh directory
containing these scripts. Run the following in order.

```text
python generate.py
python cover.py
```

Compare `cases/Case0.lean` through `cases/Case7.lean` and `cases/Cover.lean`
byte for byte with their namesakes under `formal/LeapsInBounds/Proofs/C16/`.
The scripts also print diagnostic counts. Lean checks the interval steps,
all motions of the patterns, and the complete combinatorial cover. Neither
Python nor any of its output JSON files are required for verification.

## Finding and checking the patterns

Divide the square of side 3000 into five rows of height 600 and four
columns of widths 700, 800, 800 and 700. Assign each of the sixteen centers
to one containing cell. Distinct centers cannot share a cell since their
distance is strictly greater than 1000. Number cells 0 through 19 from left
to right, starting in the bottom row.

A set of occupied cells is stored as a bit mask, least significant bit
first. The thirty masks at the top of `generate.py` are clues for finding
proofs. They were found by taking the 4,845 possibilities modulo reflection,
propagating coordinate bounds, discarding cells one at a time whenever
the contradiction persisted and greedily covering the possibilities with
the resulting smaller patterns and their images. Eight patterns remained
after this reduction. Seven are excluded by splitting one interval, while
the eighth uses the local four-by-four grid argument.

Each interval deduction uses the integer square root of 1000000 − D²,
where D bounds the separation on one axis. A pair must be separated by
strictly more than this integer on the other axis. Bounds also rule out
one of the two signs. The script tries several orders for the deductions
and drops unused steps. In `counts.json` each record gives the number of
bytes before local resource options, gap deductions, splits and applications
of the grid lemma for one pattern.

`cover.py` prunes the 167 distinct reflections and whole-row translations
to 112 images while preserving coverage. The Lean checker starts with a
bit for each retained pattern. Whenever it selects a cell to be empty, it
clears all bits corresponding to patterns that need that cell. At least
one bit survives every choice of four empty cells, so the remaining
occupied cells must contain a forbidden pattern.

OpenAI Codex derived and formalized this argument and wrote the scripts.
