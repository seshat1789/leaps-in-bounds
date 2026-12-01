# Realizable order types of ten planar points

Between **3,721,254,499 and 3,924,160,291** order types on ten distinct, spanning planar points admit real coordinates. Collinear triples are allowed. Relabelings and reflections are identified. The [full abstract count](../ten-point-order-types) in this convention is 3,941,113,122. Realizability is constant across the acyclic reorientations of one projective type. Given a real projective realization, any chamber in its dual arrangement specifies an affine chart for all ten points.

## Exact counts for small numbers of collinear triples

| Collinear triples | Realizable order types | Nonrealizable order types |
|---|---:|---:|
| None | 14,309,547 | 10,635 |
| One | 109,649,150 | 109,875 |
| Two | 366,369,232 | 514,164 |
| Three | 701,863,207 | 1,435,509 |
| Four on four distinct lines | 853,665,998 | 2,657,589 |
| Four on one four-point line | 7,874,239 | 4,165 |
| **At most four** | **2,053,731,373** | **4,731,937** |

Across the overlapping family with at most two lines containing three or more points, **548,312,911** order types are realizable and **676,453** are nonrealizable. Every realizable type in these two tables has a rational realization. A rational projective configuration admits a rational chart in every open chamber. The uniform row agrees with the published general-position counts. [Finschi, Chapter 7](https://finschi.com/math/publ/2001-08-31_Finschi_A-Graph-Theoretical-Approach-for-Reconstruction-and-Generation-of-Oriented-Matroids.pdf#page=171) · [Classification with four collinear triples](../four-triple-geometry) · [At most two multiple lines](../two-multiple-lines) · [Exact subtotals](profile-reference.json)

## Upper bound

The [signed obstruction certificates](../ten-point-specializations) rule out 242 uniform and 420,713 nonuniform projective classes. For a configuration with multiple lines of sizes m, the chamber count F is 46 minus the sum of (m−1)(m−2)/2. This follows by replacing the pairwise intersections within each flat by a single vertex of its true multiplicity. For a connected projective class without label symmetries every chamber gives a distinct order type. For a symmetric class we use the exact signed automorphism action on the chambers. The 17 uniform and 897 nonuniform symmetric exclusions were recovered by canonicalizing their signed words and identified in the independently checked symmetry census. Subtracting the 10,635 uniform and 16,942,196 nonuniform excluded order types from the full abstract count gives the upper bound.

## Lower bound

The [realization and extension calculation](../four-triple-lift) gives a lower bound on the reciprocal symmetry mass of each of 4,905 disjoint incidence shapes. In symbols, this is a bound on the sum of 1/g over realizable projective classes of the shape, where g is the projective automorphism group order. Partition the shapes by their multiple-line sizes. Every projective class in the same part has the same number F of chambers. For each of its verified realizable symmetric classes, add the nonnegative difference between its number of chamber orbits and F/g. This correction follows from Burnside's lemma. It holds for a lower mass estimate because that estimate applies to the whole real population. The mass of the identified real symmetric classes alone is also a lower bound, so the larger of the two masses can be used. Round up inside each of the 96 disjoint parts, sum, and add the disconnected near-pencil’s unique order type.

The signed symmetry census identifies 26,613 realizable connected symmetric classes in fully classified sectors. These sectors contain all types with at most four zero brackets, all with at most two multiple lines, and all with a line containing at least five points. Within each sector the signed obstruction stream is a subset of the nonrealizable types whose cardinality equals the independently classified number of nonrealizable types. The symmetry correction uses each signed key once across the union. An independent calculation uses a common integer scale of 720 and checks every one of the 53,999 symmetric records against the signed-circuit and projective-frame audit. The exact subtotals were computed separately by taking F times the number of projective classes and subtracting F minus the number of chamber orbits for each symmetric class. [Classified sector checks](reference.json) · [Long-flat classification](../long-flat) · [Three-triple sources](../stratified-lift)

## Reproduce the result

Keep the sibling research folders together. Follow the [abstract count replay](../ten-point-order-types) and [refined line-count replay](../four-triple-lift) to produce ORDER_CACHE and LIFT_CACHE. Supply the two original files listed in the [specialization proof](../ten-point-specializations) to export its signed exclusions. Use Python 3.11 or later with assertions enabled and Node.js 18 or later.

    python ../ten-point-specializations/replay.py certs_3_10_nonrealizable.jsonl n_n9r6.zip --words-output nonreal-words.txt
    python replay.py --nonreal-words nonreal-words.txt --order-cache ORDER_CACHE --lift-cache LIFT_CACHE --cache OUTPUT

The entry point verifies stream hashes, reconstructs the canonical exclusion list, runs both interval calculations and independently reproduces all exact profile subtotals. The cache includes the excluded symmetry keys and the proof contributions for every part.

OpenAI Codex with GPT-6.2 Astra researchers prepared and cross-checked this computation.
