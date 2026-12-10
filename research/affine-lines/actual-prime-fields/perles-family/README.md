# The 16 real Perles extension types over finite fields

Which of the sixteen real, unsigned, ten-point incidence types containing a nine-point Perles configuration are realizable over F_q? In every characteristic other than 2 or 5, **all sixteen occur whenever the nine-point configuration exists**. In characteristic 2, two occur at q = 4 and eight occur at every larger admissible q. In characteristic 5, six occur at q = 5 and eleven occur at every larger q.

The base exists precisely when t² − t − 1 has a root in F_q. For q = pᵉ, this holds if p = 5, if p ≡ ±1 modulo 5, or if e is even. Each entry below counts distinct positions for a tenth point after the nine labelled points have been fixed. The resulting ten-point type is identified up to arbitrary relabeling, including changing which point is marked as the tenth. Either quadratic root gives the same table. A type is representable exactly when its entry is positive. Row numbers are zero-based. [Original catalogue](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz) · [Normalization of the nine points](../free-perles/README.md)

| Catalogue row | Other characteristics | Characteristic 2 | Characteristic 5 |
|---:|---:|---:|---:|
| 3671 | q² − 14q + 51 | q² − 14q + 40 | q² − 14q + 45 |
| 3672 | 2q − 12 | 2q − 8 | 2q − 10 |
| 3674 | 4q − 32 | 4q − 16 | 4q − 20 |
| 3675 | 2 | 0 | 0 |
| 3676 | 4 | 0 | 0 |
| 3678 | 4 | 0 | 0 |
| 4412 | 4q − 20 | 4q − 16 | 4q − 20 |
| 4532 | 4 | 0 | 4 |
| 4565 | 4q − 24 | 4q − 16 | 4q − 20 |
| 4596 | 4 | 0 | 4 |
| 4599 | 4 | 0 | 0 |
| 4724 | 2 | 2 | 2 |
| 4799 | 4 | 0 | 0 |
| 4939 | 4 | 0 | 4 |
| 6787 | q − 4 | q − 4 | q − 4 |
| 6797 | 1 | 1 | 1 |

## Why the classification exhausts the possibilities

The nine base points determine fifteen distinct secants. For a tenth point, the set of secants containing it determines every new collinear triple. There are three cases.

- A point on no secant has the free extension type. Its available positions are given by the exact secant-union count.
- A point on just one secant L has q + 1 − k possible positions on that line, where k is the number of distinct intersections with other secants. Each base point on L is among those intersections.
- For a set of at least two secants, the placement is unique if those lines form exactly the full set through an intersection outside the base. Otherwise its count is zero.

The checker computes the full set of lines through each intersection. The only possible changes from the characteristic-zero arrangement occur at 2 or 5, as certified by the integral triple determinants of its secants. It computes the three cases above in each characteristic regime. [Secant arrangement and proof of the exceptional-prime list](../free-perles/finite-count/README.md)

For each catalogue row the checker tries every deletion and every bijection from the labelled nine-point core to that deletion which preserves the collinear triples. It collects the resulting sets of secants, deduplicates them, and sums their placement counts. The sixteen rows partition all the secant sets attainable over the reals. At characteristic 2 exactly nine additional positions give types outside these sixteen; at characteristic 5 there are six such positions. Both totals are independent of q when the base exists. For each regime, including the additional positions yields q² + q − 8, the number of points of the projective plane after the nine base points are removed.

## Replay

Run `python replay.py` from this directory in a checkout of the research fork. The script uses standard Python 3 and the sibling secant arithmetic package. Pass `--catalogue /path/to/r03n10.txt.xz` to verify every source row against the original archive. Pass `--direct` with Node.js available to compare every table entry against an independent enumeration at q = 4, 5, 9, 11, 16, 19 and 25. For a different directory layout, give the path to the sibling secant replay with `--geometry`. [Symbolic replay](replay.py) · [Direct finite-plane enumeration](enumerate.cjs) · [Catalogue rows](rows.json)

OpenAI Codex prepared the classification. A separate GPT-6.2 Astra researcher independently enumerated the small planes and tested both roots wherever both exist. The table counts unsigned matroid incidence patterns. The catalogue is due to [Matsumoto, Moriyama, Imai and Bremner](https://doi.org/10.1007/s00454-011-9388-y).

The nine additional positions in characteristic 2 and six in characteristic 5 realize exactly five additional catalogue types. [Catalogue rows and certificate](exceptional/README.md)

Accounting for repeated Perles deletions gives the number of literal unlabelled ten-point subsets of each type in the whole projective plane. [Whole-plane counts and PG(2,4) enumeration](subsets/README.md)

There are 24 simple abstract extension types in the full catalogue. Three are impossible over every field. [Three obstructions, exhaustive construction and catalogue scan](obstructions/README.md)

Row 6797 has five Perles deletions and one unlabelled projective orbit. Its projective stabilizer has order 10 or 20 depending on the characteristic. [Group action and proof](five-deletions/README.md)

The complete unlabelled projective orbit table counts all 21 field-realizable rows over each finite field. [Per-row and total orbit counts](all-orbits/README.md)

For fixed catalogue labels, the realization classes are also known over every finite field. [Label-preserving counts and automorphism factors](labelled/README.md)
