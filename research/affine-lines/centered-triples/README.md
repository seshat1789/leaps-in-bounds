# Realizability when all dependent triples share one point

This package classifies simple rank-three projective configurations of ten points in which exactly two, three, or four dependent triples all contain one common point. Their other labels are disjoint pairs, and every other triple is independent. Four is the maximum: the common point has only nine other labels available. Marking one label up to projective oriented-matroid automorphism gives an affine type on nine lines.

| Dependent triples | Abstract projective types | Rational projective types | Nonrealizable projective types | Abstract markings | Rational markings | Nonrealizable markings |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 5,620,552 | 5,612,231 | 8,321 | 56,191,684 | 56,108,530 | 83,154 |
| 3 | 1,562,262 | 1,558,380 | 3,882 | 15,618,907 | 15,580,186 | 38,721 |
| 4 | 114,385 | 113,814 | 571 | 1,141,874 | 1,136,168 | 5,706 |
| **Total** | **7,297,199** | **7,284,425** | **12,774** | **72,952,465** | **72,824,884** | **127,581** |

Every rational count has a complete signed integer witness cover. Independent determinant verification checked all 874,131,000 signs across the three degrees. The certified exclusions and the rational classes partition each abstract stratum, so the real and rational counts coincide.

## Reproduction

Use Python 3.10+ and a C# compiler with System.Numerics. Keep the directory beside maximum-flat (its CountCore.cs supplies the signed parent and pencil routines). Node.js 18+ and the sibling long-flat/extensions.cjs are needed for the optional independent enumeration.

    python replay.py --catalogue-cache CATALOGUE --two-obstructions TWO --star-obstructions STARS --cache OUTPUT --csc csc

On Linux with Mono use --csc mcs --runner mono. Add --independent-enumeration for a second per-parent Burnside count. Repeated --degree arguments select individual degrees; the default runs all three.

* CATALOGUE is the output cache from the nine-element abstract catalogue replay. It contains positive-parents.txt, negative-parents.txt and the corresponding positive-actions.txt and negative-actions.txt. The underlying [positive sign archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [negative dual sign archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) accompany the [Fukuda--Miyata--Moriyama classification](https://arxiv.org/abs/1204.0645).
* TWO is the output directory from the two-triple obstruction replay, containing positive.bin and negative.bin for the intersecting triples.
* STARS is the output directory from the three- and four-triple star obstruction replay, containing star3-positive.bin, star3-negative.bin, star4-positive.bin and star4-negative.bin.
* OUTPUT is a writable directory for enumeration streams, witness blocks, unresolved records after each solver pass, and the final result.json.

The archived complete replay is reference.json. For each degree it reports the number of verified integer matrices and SHA-256 for each witness stream, the number of markings, the distribution of projective automorphism-group orders, and the sum of 1/|Aut| over rational projective classes. Each positive eligible class stream also has a pinned SHA-256 in replay.py. The independent enumeration compares each parent's raw, projective and marked counts before summing.

## Completeness and certificates

The common point is unique. Its deletion is uniform, so each type has a unique parent among the 4,381 realizable and one nonrealizable uniform nine-element types. At every old point, the possible new signs are the rays and sectors of its cyclic rank-two contraction. Compatible choices across all old pairs describe a single-element extension. Restricting the zero pairs to a matching of the required size gives exactly this incidence pattern. The single-element extension theorem of Las Vergnas characterizes localizations by their rank-two contractions. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

For each signed suffix, the C# enumeration minimizes the pair of its zero and positive masks over parent automorphisms and reversal of the new column sign. Since every automorphism fixes the common point, the subgroup preserving the signed suffix up to reversal is the complete projective automorphism group. Its label orbits give the marking count. The optional JavaScript check instead applies Burnside's lemma to raw suffixes, and to pairs consisting of a suffix and a marked label. A group element fixing a suffix contributes its number of fixed labels, including the common point, to the marked count.

The 22-byte deletion records store the parent catalogue index, the two 36-bit pair masks, the marking count and the stabilizer order, little-endian as iQQBB. Each imported obstruction must occur exactly once with all bytes intact. The proof packages obtain their exclusions from certified nonrealizable uniform ten-point seeds. Every collapsed triple has a private point, so a hypothetical straight realization permits restoring all the seed signs, one private point at a time. The seed inequalities also give direct determinant contradictions in these strata.

For each eligible type the solver chooses a rich line as the line at infinity, fixes abscissa gaps, and solves homogeneous linear inequalities in the remaining ordinate gaps and a direction parameter. The degree-two search also uses charts whose two axes are private points from different triples. Numerical candidates are rounded to integer homogeneous columns, the original representative signs are restored, and exact determinants decide acceptance. CheckCoordinates.cs is a separate implementation that expands each of the 120 determinants, falls back to arbitrary-precision integers on overflow, and checks every pending record byte-for-byte before the next pass. The final pending files are empty for all three degrees.

The computations and software were produced with OpenAI GPT-6.2 Astra.
