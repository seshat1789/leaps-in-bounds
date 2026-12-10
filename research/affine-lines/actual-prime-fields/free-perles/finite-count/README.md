# Counting free extensions of the Perles configuration over finite fields

Fix a labelled realization of the nine Perles points in the projective plane over the finite field F_q. A tenth point is free if it lies on none of the lines through two original points. The number of available positions is **q² − 14q + C**.

| Characteristic of F_q | C | Points on exactly 2 secants | On 3 | On 4 | On 5 |
|---|---:|---:|---:|---:|---:|
| 2 | 40 | 2 | 9 | 6 | 4 |
| 5 | 45 | 14 | 7 | 5 | 4 |
| Every other characteristic | 51 | 32 | 1 | 5 | 4 |

The count is for a fixed base configuration, before identifying placements under symmetries. It applies to either choice of a root when there are two. For instance, there are zero available positions over F₄ and F₅, six over F₉, and eighteen over F₁₁. Over F₂₅ there are 320.

## Fields admitting the nine points

Write q = pᵉ. The normalized coordinates require a root of t² − t − 1. When p = 5 there is one root. When p ≡ 1 or 4 modulo 5 there are two roots already in F_p. For every other prime, including 2, the polynomial is irreducible over F_p, and there are two roots in F_q exactly when e is even. When no root exists, the nine-point configuration itself has no realization. The normalization and its catalogue identification are in the [prime-field certificate](../README.md).

## Counting the intersections

There are 15 distinct secants. The four horizon points give one of them, so every free placement is affine. In the normalized chart, every nonzero triple determinant of the base points has norm ±1 in the ring of integers Z[t], with t² = t + 1. The incidences among the nine points and the distinctness of the 15 secants therefore persist over every field admitting a root.

Each secant contains q + 1 points. At an intersection lying on m secants, summing line sizes counts the point m times, so subtract m − 1 from this sum. Subtracting the resulting union size from q² + q + 1 gives the formula above. For example, in the generic row the correction is 32 + 2·1 + 3·5 + 4·4 = 65, yielding C = 51.

To verify the table, take the cross product of each pair of original points and retain one representative per secant. For every triple of the 15 lines, compute the determinant of their three coefficient vectors. Its vanishing is exactly concurrence. The 455 tests take place in Z[t]. The only primes dividing any nonzero determinant norm are 2 and 5, so all other characteristics have precisely the generic intersection pattern. At 2, reduce in F₄ with t² = t + 1. At 5, substitute t = 3. Extending a field further preserves equality and inequality for every determinant. In each case group the pairs of secants by the full set of lines through their intersection to obtain the multiplicities in the table.

## Verification

Run `python replay.py` with standard Python 3. The script computes the exceptional primes from the determinants, derives all three rows, and separately checks every affine position against all 36 original pairs over F₄, F₅, F₉ and F₁₁. [Replay script](replay.py)

OpenAI Codex prepared this certificate. A separate GPT-6.2 Astra calculation independently recovered all three multiplicity distributions. For background on the classical nine-point configuration, see [*On Perles’ Configuration*](https://arxiv.org/abs/2408.09370).
