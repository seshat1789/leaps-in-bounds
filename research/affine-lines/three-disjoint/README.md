# Ten-point types with exactly three disjoint dependent triples

For simple rank-three projective arrangements of ten labeled positions modulo projective oriented-matroid equivalence, suppose exactly three determinants vanish and their label triples are pairwise disjoint. There are **225,272 abstract projective types**. Exactly **224,692 admit rational coordinates** and **580 are nonrealizable**. Distinguishing one of the ten labels gives 2,250,709 affine markings, of which 2,244,985 are realizable and 5,724 are nonrealizable.

| Type of the nine-element deletion | Parents | Raw extensions | Abstract types | Abstract markings | Rational types | Rational markings | Nonrealizable types | Nonrealizable markings |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Realizable | 540 | 247,781 | 224,850 | 2,246,549 | 224,692 | 2,244,985 | 158 | 1,564 |
| Nonrealizable | 3 | 1,246 | 422 | 4,160 | 0 | 0 | 422 | 4,160 |

## Source-only replay

Use Python 3.10+ and Node.js 18+, with assertions enabled, and a C# compiler with System.Numerics. Supply seed-proofs.jsonl.gz from the one-triple package. The seed pack contains 242 newly verified biquadratic-final-polynomial contradictions for uniform ten-element types.

    python replay.py --cache cache --seeds seed-proofs.jsonl.gz --positive r_n9r3.zip --negative n_n9r6.zip --csc csc

On Linux with Mono add --csc mcs --runner mono. Omitting --positive and --negative downloads the [positive sign archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [negative dual sign archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) accompanying the [Fukuda--Miyata--Moriyama classification](https://arxiv.org/abs/1204.0645). All three input SHA-256 values are pinned. The replay reconstructs the abstract types, checks the obstructions, constructs integer witnesses for every remaining type, and checks all 26,963,040 determinant signs with independent Python integer arithmetic. It writes the aggregate and pass receipts to cache/geometry.json. Coordinate generation uses no source realization matrices.

## Enumeration

Exactly one point lies on none of the three dependent triples. Deleting it gives a nine-element parent consisting of three collinear triples covering all nine labels. The FMM catalogues have 540 positive and three negative parents with this incidence pattern. Conversely all simple extensions introducing no new dependent triples have the required incidence pattern. At each old point enumerate the open sectors of its cyclic rank-two contraction and impose antisymmetry of the new signs at every old pair. The single-element extension theorem of Las Vergnas makes these local compatibility tests sufficient. The two orientations of the new column describe one projective assignment. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

At the unique free point all nine projected directions are distinct. Its cyclic pencil, considered with all nine cuts and the two orientations, determines 18 possible label orders. A projective frame normalizes all representative signs. Take the least complete key across the 18 orders; equal minima recover all label-orbit identifications. Since deletion of the free point is invariant, keys need only be compared within a single FMM parent. The replay selects the least antipodally normalized suffix in that class. A separate census minimized all suffixes over the independently reconstructed signed parent automorphism groups and verified every marking count, and a third C# contraction enumerator confirmed the raw subtotal of every parent.

## Nonrealizability

A single triple of a uniform seed can be collapsed if the two surviving matching products have opposite signs in every affected pivoted three-term Grassmann--Pluecker relation. Three disjoint collapses can be combined because each pivot belongs to at most one collapsed triple. Across the 242 uniform forbidden seed words, 837 occurrences pass these checks. All retain direct exact contradictions: protected bracket factors stay nonzero and a strict comparison survives. Their projective keys give 580 forbidden classes. Independently, moving one private point of each triple restores either sign while preserving all remaining signs and zeros, so a realization would realize the forbidden seed.

## Rational witnesses

Choose one point from each of two different triples as the x- and y-axis directions at infinity. The other eight columns are finite; the two chosen triples each specify an axis-parallel segment, and the third triple gives one finite collinearity. The contraction signs fix the x and y orders, each with one tie. After fixing ordered integer abscissae, the ordinate of the middle-x point of the finite triple is determined by linear interpolation of its two endpoints. Its ordinate is distinct from the sole tied pair. Remove this ordinate and express the other six distinct levels by their five positive consecutive gaps, taking the lowest level as zero. Reinserting the interpolated ordinate gives six order inequalities. The 55 nonzero finite triple signs are additional homogeneous linear inequalities in these five gaps. Multiplication by the positive endpoint abscissa difference clears the interpolation denominator.

The native solver tries different abscissa gaps and 54 choices of axis points. A phase-I simplex returns candidate positive gaps. The solver rounds them and restores the input column signs, accepting only if all 120 determinant signs agree exactly. Independent arbitrary-precision integer code decodes and checks every resulting matrix. On the reference run the first pass realized 224,609 types and the second realized the remaining 83. The reference census and stream hashes determine the requested sign patterns uniquely.

The computations and software were produced with OpenAI GPT-6.2 Astra.
