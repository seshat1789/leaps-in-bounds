# Label-preserving projective realization classes for the 21 Perles rows

Fix one of the ten-element matroids below with its original catalogue labels. Two realizations are equivalent if one transformation in PGL(3,q) sends the point with each label to the point carrying that same label in the second realization. The table gives the exact number of equivalence classes over every finite field. For example, the free extension (row 3671) has 12 such classes over F₉. Forgetting the labels gives four classes over that field. [Unlabelled counts](../all-orbits/README.md)

The table applies when the Perles base has a realization. For q = pᵉ, this requires p = 5, p ≡ ±1 modulo 5, or e even. Otherwise every entry is zero. The first two numeric columns are the full incidence automorphism order A and the number d of Perles deletions. The indices are zero-based. [Original catalogue](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz)

| Row | A | d | Other admissible characteristics | Characteristic 2 | Characteristic 5 |
|---:|---:|---:|---:|---:|---:|
| 3671 | 4 | 1 | 2q² − 28q + 102 | 2q² − 28q + 80 | q² − 14q + 45 |
| 3672 | 2 | 1 | 2q − 12 | 2q − 8 | q − 5 |
| 3674 | 1 | 1 | 2q − 16 | 2q − 8 | q − 5 |
| 3675 | 2 | 1 | 2 | 0 | 0 |
| 3676 | 1 | 1 | 2 | 0 | 0 |
| 3677 | 2 | 1 | 0 | 0 | 1 |
| 3678 | 1 | 1 | 2 | 0 | 0 |
| 3680 | 24 | 6 | 0 | 2 | 0 |
| 4412 | 1 | 1 | 2q − 10 | 2q − 8 | q − 5 |
| 4532 | 1 | 1 | 2 | 0 | 1 |
| 4565 | 1 | 1 | 2q − 12 | 2q − 8 | q − 5 |
| 4596 | 1 | 1 | 2 | 0 | 1 |
| 4599 | 1 | 1 | 2 | 0 | 0 |
| 4600 | 2 | 2 | 0 | 2 | 0 |
| 4724 | 2 | 1 | 2 | 2 | 1 |
| 4799 | 1 | 1 | 2 | 0 | 0 |
| 4821 | 1 | 1 | 0 | 0 | 1 |
| 4939 | 1 | 1 | 2 | 0 | 1 |
| 4942 | 2 | 2 | 0 | 2 | 0 |
| 6787 | 4 | 1 | 2q − 8 | 2q − 8 | q − 4 |
| 6797 | 20 | 5 | 2 | 2 | 1 |

## From literal subsets to labelled realizations

Let G be the order of PGL(3,q) and h the stabilizer order of a nine-point base, equal to four in characteristic 5 and two elsewhere. Write n for the number of tenth-point placements of this row for a fixed base, allowing relabeling to recognize the row. The total number of literal unlabelled ten-point subsets of the plane of this type is G n/(h d). Each subset admits exactly A identifications with the fixed abstract labelled matroid. The action of PGL on these labelled realizations is free because fixing all labels fixes a projective frame pointwise. Dividing by G gives the label-preserving count **A n/(h d)**. [Whole-plane subset count](../subsets/README.md) · [Placement polynomials](../README.md) · [Five exceptional rows](../exceptional/README.md)

## A second computation with fixed labels

Choose once and for all a Perles deletion of the labelled row and an identification of its remaining labels with the nine-point chart. In this fixed labelling the unique affine normalization leaves only the root t of t²−t−1 and the position of the tenth point. No nonidentity projective transformation fixes all the normalized base labels. For each root, the specified collinear triples require the new point to lie on precisely one prescribed set of old secants. The secant intersection calculation gives its placement polynomial. Multiplying by the number of roots gives the labelled count directly. The checker tries every permissible core identification and verifies that all give the same coefficient triple in each characteristic regime. It then verifies the polynomial identity with A n/(h d) separately for each row and regime. [Secant arrangement](../../free-perles/finite-count/README.md)

## Replay

Run `python labels.py /path/to/r03n10.txt.xz` in this directory of the research fork. The verifier checks the catalogue SHA-256, computes incidence automorphism orders by matching all triple data, tests the ten possible deletions per row, and checks all 63 polynomial identities. Add `--json` for coefficient triples [a,b,c] meaning aq²+bq+c. [Replay script](labels.py)

OpenAI Codex prepared this certificate. A separate GPT-6.2 Astra researcher independently enumerated the incidence automorphisms of all 21 rows, recovering the same three factors A/d.

Allowing field automorphisms gives semilinear classes and their minimal fields of definition. [Frobenius descent and query tool](../semilinear/README.md)
