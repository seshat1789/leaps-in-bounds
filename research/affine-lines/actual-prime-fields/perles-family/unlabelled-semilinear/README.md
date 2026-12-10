# Unlabelled semilinear classes of ten-point Perles extensions

For each of the 21 field-realizable rows, the query below counts ten-point subsets of PG(2,q) up to PΓL(3,q). The ten labels and the choice of a Perles deletion may both be forgotten. It also gives the cycle lengths of Frobenius acting on the unlabelled PGL classes. The symbolic calculation uses the fifteen secants and divisors of the field degree; it does not enumerate the points of the plane.

| Field order q | 4 | 5 | 9 | 11 | 16 | 19 | 25 | 49 | 64 | 81 | 121 | 125 | 625 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Unlabelled semilinear classes, all rows | 5 | 8 | 25 | 68 | 42 | 196 | 92 | 627 | 356 | 867 | 3,783 | 1,328 | 24,590 |

For example, over F₉ there are 46 unlabelled linear classes. Frobenius fixes four and exchanges the remaining 42 in pairs, yielding 25 semilinear classes. Two fixed classes belong to row 3671 and one each to 6787 and 6797. The Perles base requires a root of t²−t−1, which F₃ does not contain. Thus these fixed unlabelled classes have no realization by ten individually F₃-rational points. The cycle lengths reported here refer to unlabelled PGL classes. [Unlabelled linear counts](../all-orbits/README.md) · [Label-preserving descent](../semilinear/README.md)

## Returning Frobenius to the chosen chart

Let q=pᵉ admit the base. Choose a root t and write u=1−t. The incidence rotation r sends the chart of t to that of u by the affine matrix with columns (1,u) and (u,1), fixing the origin. On chart labels it acts by the cycles (0 2 1 3) and (5 7 6 8), fixing 4. Since tu=−1 and t+u=1, applying r twice swaps the two coordinates. Applying it four times gives the identity, even on homogeneous representatives with final coordinate unchanged. Frobenius σ acts on both roots and points, and commutes with r on the union of charts. The linear stabilizer H of the chosen base has order h=4 in characteristic 5 and h=2 otherwise. [Base stabilizer and root equivalence](../../free-perles/orbits/README.md)

For a divisor d of e, put s=pᵈ and m=e/d. To count the PGL orbits fixed by σᵈ, average the fixed placements of the h maps g=rʲσᵈ that return to the chosen chart. When p=5 all four j occur. Otherwise j is even if σᵈ fixes the root and odd if it exchanges the two roots. The latter case occurs precisely when the prime field has no root and d is odd. This average counts fixed H-orbits: on an H-orbit stabilized by σᵈ, the sum over the lifts counts h pairs of a point and a lift fixing it. An orbit moved to a different orbit contributes zero.

Seventeen rows have a unique Perles deletion, so the resulting fixed-orbit count is already unmarked. In each of the four multiply deletable rows (3680, 4600, 4942 and 6797), the whole ten-point set has a single unmarked PGL orbit whenever the row exists. That orbit is fixed by every Frobenius power. [Exceptional orbit proofs](../exceptional/orbits/README.md) · [Five-deletion case](../five-deletions/README.md)

## Fixed points of one lift

The m-th power B of g is linear and equals r^(jm). Let W be the whole three-dimensional homogeneous vector space or the two-dimensional subspace of a g-stable secant. For each eigenvalue λ of B in F_s, put k = dim(W ∩ ker(B−λI)). Its contribution to the number of fixed projective points is (sᵏ−1)/(s−1). Sum over the distinct eigenvalues. All eigenvalues needed here are in the prime field.

To see this, a fixed projective point spans a g-stable line. The action on a vector in that line is multiplication by a scalar followed by σᵈ on coefficients. The m-th power on the line is multiplication by the norm of that scalar, which lies in F_s. On each λ-eigenspace the g-action can be multiplied by a scalar of norm λ⁻¹ since the finite-field norm is surjective. This rescaling leaves projective fixed points unchanged and makes the m-th power the identity. Galois descent identifies the resulting invariant k-dimensional vector space over F_s and its projective points. Only eigenspaces are used; diagonalizability of B is unnecessary. [Keith Conrad, *Galois Descent*](https://kconrad.math.uconn.edu/blurbs/galoistheory/galoisdescent.pdf)

- If jm ≡ 0 modulo 4, B is the identity. The fixed counts in the plane and on a stable secant are s²+s+1 and s+1.
- If jm ≡ 2, B swaps x and y. Its fixed eigenline in the projective plane is x=y, with one additional eigendirection [1:−1:0] in odd characteristic. The plane count is s+1 in characteristic 2 and s+2 otherwise. Every stable secant meets the diagonal once; none coincides with it. In odd characteristic add one if the secant also contains [1:−1:0].
- If jm is odd, the returning lift is in characteristic 5. B has three distinct eigendirections over the prime field, the origin and [1:±1:0]. Count these in W.

The lift permutes the fifteen secants by rʲ. An intersection of two or more secants is fixed exactly when its full set of incident lines is invariant. On each stable secant subtract its fixed intersections from its fixed-point count to obtain the fixed positions lying on only that secant. Subtract the union of fixed points on all secants from the plane count to obtain free positions. Base points are excluded from the ten-point rows. Each remaining fixed position is assigned to its catalogue row by its full set of secants. [Incidence and exceptional-prime calculation](../README.md)

For each row, let F(d) denote the number of unmarked PGL classes fixed by σᵈ. In increasing order of d dividing e, subtract the exact-length class counts for proper divisors of d from F(d). Divide the result by d to get the number of cycles of length d. The sum of those cycle counts is the requested number of semilinear classes.

## Query and reproduce

Run `python count.py /path/to/r03n10.txt.xz 3 2 --row 3671` for the free row over F₉. Replace 3 and 2 by another prime and positive degree, or omit `--row` to return all rows. The example returns two cycles of length one and one cycle of length two. An inadmissible field returns zero counts.

With Node.js available, add `--direct` to check twelve small planes or `--extended` to include F₆₂₅. The independent enumeration finds the base stabilizer and a returning Frobenius map by exhausting affine frame images. It canonicalizes full ten-point sets when the deletion is ambiguous, then follows actual Frobenius cycles. The extended replay compares the full cycle spectra, the linear counts, and the semilinear counts for all **273** row–field combinations. [Symbolic query](count.py) · [Direct finite-plane verifier](direct.cjs) · [Original catalogue file](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz)

OpenAI Codex prepared this certificate. Separate GPT-6.2 Astra researchers independently derived the semilinear fixed-point calculation and enumerated the small-plane orbits.
