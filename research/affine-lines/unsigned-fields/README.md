# Fields of realization for the 5,249 simple rank-three matroids on ten elements

Of the 5,249 incidence patterns in the Matsumoto catalogue, 4,897 can be drawn with rational coordinates, 4,942 with real coordinates and 5,019 with complex coordinates. Exactly 5,094 admit a linear representation over some field. These counts forget orientation. A pattern specifies exactly which triples of ten distinct projective points are collinear. The [characteristic table](../field-characteristics) gives the eligible prime characteristics for every pattern. [The larger catalogue](../unsigned-all-rank-three) includes all 10,037 rank-three matroids with loops and parallel elements allowed. Each row of [the catalogue](catalogue.tsv) uses its zero-based index in the original rank-three ten-element file, which also includes nonsimple matroids. [Original enumeration](https://doi.org/10.1007/s00454-011-9388-y) · [Archived catalogue used here](https://github.com/gmou3/matroid-database/tree/c6a34ea1a8eb4279479b0811378f2a834e8f0b74)

| Smallest field category admitting a realization | Incidence patterns | Evidence |
|---|---:|---|
| Rational | 4,897 | [Integer matrices in the original catalogue labeling](../unsigned-rational) |
| Real, with minimum real coordinate degree two | 35 | [Field obstructions and signed class lists](irrational.json) |
| Real, with minimum real coordinate degree three | 10 | [Projective-frame eliminants and cubic models](../dense-minimum-fields) |
| Complex, with no real realization | 77 | [Exact models and necessary fields](../unsigned-complex) |
| Positive characteristic only | 75 | [Universal obstructions and finite-field witnesses](../unsigned-finite) |
| No field | 155 | [Universal obstructions](../unsigned-finite) |

All real signed realizations of each of the 45 irrational patterns have the same minimum real coordinate degree. Sixteen of the 35 quadratic patterns contain a nine-point Perles restriction. The other 19 and all ten cubic patterns have rationally representable proper minors. In particular these 29 patterns and the Perles matroid are a complete forbidden-minor list **among real simple rank-three matroids of size at most ten**. For each of the ten cubic patterns a further [incidence-only proof](../algebraic-characteristics) forces a cubic subfield even in complex realizations. The unrestricted finite census of excluded minors for Q, R and C is given below. [Signed field classification](../minimum-coordinate-degree) · [Rational approximation at lower incidence weight](../rational-density)

The 77 complex-only patterns have an especially short field classification. In characteristic zero, 55 require and suffice with a square root of −3, 20 with a square root of −1, one with a square root of −7 and one with a primitive fifth root of unity. Necessity follows from universal projective-frame identities, and each required field has a witness matrix. Of the 230 patterns without complex models, exactly 64 can be represented in characteristic two, eight in characteristic three and three in characteristic five. Each of these 75 permits just its listed characteristic. [Complex-only certificates](../unsigned-complex) · [Positive-characteristic certificates](../unsigned-finite)

## Independent controls and excluded minors

The archive contains 201 unorientable ten-point patterns. Those are impossible over the reals. Among the other patterns, 106 have projective-frame contradictions in characteristic zero. The compact rational witness table checks all 587,640 three-column determinants directly in catalogue label order. An independent isomorphism search reconstructs the underlying matroid of each irrational signed class, matches its rich lines against the source catalogue and checks that all four evidence sets cover exactly the 5,249 simple rows. [Universal incidence contradictions](../unsigned-incidence-exceptions)

Corey and Luber's work on complex realization spaces supplies an external check on the densest configurations. Exactly 151 catalogue patterns have every point on at least three lines of size at least three. Their published file of 44 complex-nonrealizable patterns agrees with this calculation on every individual index, leaving 107 realizable. [Corey and Luber](https://arxiv.org/abs/2307.11915) · [Their ten-point data](https://github.com/dcorey2814/matroidRealizationSpaces/tree/9b1a60a9785a7be75819091c550df44ac64b6557/d3n10/data)

| Elements | Excluded minors for Q | Excluded minors for R | Excluded minors for C |
|---:|---:|---:|---:|
| 7 | 1 | 1 | 1 |
| 8 | 1 | 1 | 0 |
| 9 | 5 | 4 | 6 |
| 10 | 75 | 48 | 35 |

The [full lists](reference.json) identify the source indices of the excluded minors. Each rank-three restriction of a realizable pattern is realizable. Conversely one may extend a smaller realization by a generic point over the same infinite field, preserving it as a restriction. For the class representable over some field, an infinite extension of the original field suffices. Thus projections of the positive ten-point catalogue recover all positives at smaller sizes. Testing all single deletions detects minimality, since every contraction has rank at most two and is realizable over the relevant infinite field. In the simple rank-three census every pattern with at most six elements is rational.

## Reproduce the catalogue

Use Python 3.10 or later and SymPy. Run from this directory. The fetching step downloads the small published inputs from immutable revisions and verifies their SHA-256 digests. The field-specific replay scripts run before the index join. The join uses a point-color refinement followed by an exact relabeling test on dependent triples.

    python fetch_inputs.py DATA
    python catalogue.py --data DATA --rational ../unsigned-rational --exceptions ../unsigned-incidence-exceptions --complex ../unsigned-complex --finite ../unsigned-finite --irrational irrational.json --out OUT

Compare OUT/catalogue.tsv and OUT/reference.json with the two files here. A full rebuild of the irrational input uses the classified signed streams from [weight ten](../weight-ten-fields) and [weight eleven](../weight-eleven-fields), the [dense real rows](../dense-fields/solve), the long-flat stream generated by [long_part.py](../dense-fields/long_part.py), and the [nine-point parent catalogue](../abstract-census). The following additional audit uses the independently matched unsigned catalogue indices. It compares all 198 irrational signed keys, counts every real nine-point incidence pattern and tests the Perles deletions.

    python field_audit.py --catalogues DATA --parents CACHE/positive-parents.txt --weight10 CACHE/weight10.jsonl --weight11 CACHE/weight11.jsonl --dense ../dense-fields/solve/all-real.jsonl --long CACHE/long-selected.jsonl --cubic ../dense-minimum-fields/reference.json --pencil ../ten-point-order-types/pencil.cjs --comparison irrational.json --out OUT/signed-audit.json

This second command uses Node.js for the few signed long-flat keys. Its output can be compared with signed-audit.json. OpenAI Codex with GPT-6.2 Astra researchers prepared the witness tables, proof certificates and independent checks. The results are contributor research.
