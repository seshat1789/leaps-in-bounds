# Five Perles extensions specific to positive characteristic

Exactly five additional unsigned ten-point incidence types occur over finite fields beyond the sixteen real types with a Perles deletion. The following counts are the number of placements for a fixed labelled nine-point Perles configuration. Each row is the zero-based index in the original catalogue.

| Characteristic | Admissible field sizes | Catalogue row | Placements |
|---:|---|---:|---:|
| 2 | q = 4ᵏ, k ≥ 1 | 3680 | 1 |
| 2 | q = 4ᵏ, k ≥ 1 | 4600 | 4 |
| 2 | q = 4ᵏ, k ≥ 1 | 4942 | 4 |
| 5 | q = 5ᵏ, k ≥ 1 | 3677 | 2 |
| 5 | q = 5ᵏ, k ≥ 1 | 4821 | 4 |

For example, the nine exceptional positions of PG(2,4) give exactly three catalogue types; the same three types occur with the same multiplicities in PG(2,16). The five rows and the [sixteen real types](../README.md) together account for every position for a tenth distinct point in every finite projective plane PG(2,q) admitting the nine points.

## Identification and exhaustiveness

The normalized nine-point configuration determines fifteen secants. The lines through a prospective tenth point determine all its incidence data. A set of two or more secants that meet at a new common intersection in positive characteristic gives a single position for the corresponding full set of incident lines. Computing all triple determinants of the fifteen secants shows that the only exceptional characteristics are 2 and 5. Their reductions create respectively nine and six sets of incident lines that never occur over the reals. Each set corresponds to a non-base intersection, and further field extension preserves those exact incidences. The preceding calculation also enumerates the free positions and the positions on individual secants. [Intersection proof and prime list](../../free-perles/finite-count/README.md)

For each new intersection, take the twelve collinear triples on the original nine points, then add the triples formed by the tenth point and every original pair on a secant through it. The checker compares this complete set of collinear triples with every row of the archive. Vertex and pair incidence counts prune the permutation search. A verified bijection must preserve all 120 triples and nontriples, and the checker requires a unique catalogue index for each input. A second computation exhausts the small projective planes directly. Across the 21 rows, it checks that every non-base point has an identified type and that the total is q² + q − 8.

## Replay

Run `python replay.py /path/to/r03n10.txt.xz --direct` in this directory of the research fork. Python 3 performs the catalogue search and checks its SHA-256. With `--direct`, Node.js also enumerates every position for both roots when present at q = 4, 5, 9, 11, 16, 19 and 25. For a different directory layout, use `--geometry` and `--family` as shown by `--help`. [Replay script](replay.py) · [Original catalogue file](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz)

OpenAI Codex prepared this certificate. A separate GPT-6.2 Astra researcher independently identified all five rows by exact isomorphism search from direct finite-plane placements. The source catalogue is due to [Matsumoto, Moriyama, Imai and Bremner](https://doi.org/10.1007/s00454-011-9388-y).

Each of these five types has a unique unlabelled projective realization class. [Stabilizers, label-preserving classes and two orbit checks](orbits/README.md)
