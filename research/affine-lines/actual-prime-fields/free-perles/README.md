# A free tenth point for the Perles configuration over prime fields

**A freely extended Perles configuration has a realization in the projective plane over the prime field Fₚ exactly when p ≡ 1 or 4 modulo 5.** Here “free” means that the tenth point lies on no line through two of the original nine. The result gives a prime-field rule for zero-based row 3671 (human-readable line 3672) of the ten-element rank-three matroid catalogue. The calculation concerns unsigned incidence. [Original catalogue file](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz) · [Enumeration by Matsumoto, Moriyama, Imai and Bremner](https://doi.org/10.1007/s00454-011-9388-y)

## Why the quadratic is necessary

Use the chart labels 0 through 9. In any realization move the unique four-point line through 0, 1, 2 and 3 to infinity by a projective transformation over the ground field. Use 0 and 1 as the horizontal and vertical directions. Translate 4 to the origin and use 5 and 6 to fix the two independent axis scales. The prescribed incidences now give 5 = (1,0), 6 = (0,1), 7 = (1,b) and 8 = (a,1). The lines from 4 to 7 and 8 fix the directions of 2 and 3 as (1,b) and (a,1). The direction of 6–7 is that of 3, and the direction of 5–8 is that of 2. Hence a(b−1) = b(a−1) = 1. Subtracting gives a = b = t and t²−t−1 = 0. Each normalization uses points or directions that are distinct in the incidence pattern. [Nine-point chart and background](../../perles-charts.md)

The polynomial has no root modulo 2. For odd primes other than 5 its discriminant is 5, so quadratic reciprocity gives roots precisely at p ≡ 1 or 4 modulo 5. At p = 5 the sole root is 3.

## One witness for every permitted prime

Take either root t in Fₚ. The rows below give homogeneous point coordinates in chart order.

| Label | Coordinates | Label | Coordinates |
|---|---|---|---|
| 0 | (1,0,0) | 5 | (1,0,1) |
| 1 | (0,1,0) | 6 | (0,1,1) |
| 2 | (1,t,0) | 7 | (1,t,1) |
| 3 | (t,1,0) | 8 | (t,1,1) |
| 4 | (0,0,1) | **9** | **(2,2,1)** |

Reduce each triple determinant to u + vt using t² = t + 1. Its norm is u² + uv − v². Among the 84 triples on the original nine points, 12 vanish as ring elements and the other 72 have norm ±1. The 36 triples involving the tenth point have the following norms.

| Norm | −5 | −4 | −1 | 1 | 4 | 9 |
|---|---:|---:|---:|---:|---:|---:|
| Number of triples | 3 | 6 | 7 | 13 | 6 | 1 |

A determinant that vanishes at a root modulo p has norm divisible by p. For every p ≡ 1 or 4 modulo 5, all 36 norms are nonzero modulo p, so point 9 lies on none of the secants. The verifier also matches the zero triples to the catalogue under the chart-to-source permutation (0,3,2,1,4,5,8,7,6,9).

## Why five fails

At p = 5 the nine-point configuration still has exactly the required incidences. No point at infinity is free because the line at infinity is itself a secant. The affine secants include every horizontal and vertical line with coordinate 0, 1 or 3. This leaves four candidates, each on one of the following secants (pairs use chart labels).

| Candidate | Secant |
|---|---|
| (2,2) | 2–6 |
| (2,4) | 3–4 |
| (4,2) | 2–4 |
| (4,4) | 2–5 |

## Replay

Run `python replay.py` with standard Python 3 and assertions enabled. To compare all 120 triples with the original compressed source file, run `python replay.py /path/to/r03n10.txt.xz`. The replay checks the file's SHA-256, matches the original row, reproduces both norm histograms, exhausts the affine plane at 5, and checks that each root at 11 permits 18 choices. [Verification script](replay.py)

OpenAI Codex prepared this certificate with an independent GPT-6.2 Astra check. The nine-point configuration and its quadratic constraint are classical. [Perles configuration in the literature](https://arxiv.org/abs/2408.09370)

For a fixed realization over any finite field admitting it, the number of free positions is known exactly. [Count, small-characteristic exceptions and replay](finite-count/README.md)

Identifying unlabelled ten-point sets up to projective linear transformations gives a separate orbit count. [Projective orbits and stabilizer proof](orbits/README.md)
