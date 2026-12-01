# Nine-line types with a long projective flat

For a simple rank-three projective configuration on ten elements, let m be the largest number on a line. Marking one element and dualizing gives an affine arrangement of nine lines. This calculation classifies the entire stratum m >= 5. The marking count is the number of orbits of labels under projective oriented-matroid automorphisms, with relabelings and sign reversals of homogeneous representatives allowed.

| m | Abstract types | Rational types | Real irrational types | Nonrealizable types | Rational markings | Real irrational markings | Nonrealizable markings |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 325,050 | 324,839 | 4 | 207 | 3,243,696 | 28 | 2,046 |
| 6 | 3,706 | 3,706 | 0 | 0 | 36,206 | 0 | 0 |
| 7 | 42 | 42 | 0 | 0 | 356 | 0 | 0 |
| 8 | 2 | 2 | 0 | 0 | 11 | 0 | 0 |
| 9 | 1 | 1 | 0 | 0 | 2 | 0 | 0 |

There are 328,594 realizable projective types and 3,280,299 realizable markings. The rank-three near-pencil contributes its two marking orbits at m = 9. The all-parallel nine-line arrangement has rank two on adjoining the horizon and can be added separately.

## Replay

Use Python 3.10+ and Node.js 18+, with assertions enabled. A single command downloads the three Fukuda--Miyata--Moriyama (FMM) archives, checks SHA-256, enumerates all constrained extensions, checks the certificates and compares the complete classification digest with reference.json.

    python replay.py --cache cache

Add --classes cache/classes.txt to export the complete sorted stream used for the published classification hash. Each line contains its lossless canonical key, maximum flat size, number of marking orbits and field classification.

Alternatively, provide archived files explicitly.

    python replay.py --cache cache --positive r_n9r3.zip --negative n_n9r6.zip --matrices realization93_mat.zip

The [positive sign archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip), [negative dual sign archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip), and [realization matrices](https://web.archive.org/web/20110722082205id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/realization93_mat.zip) accompany the [FMM classification](https://arxiv.org/abs/1204.0645). The positive file contains 460,779 real nine-element projective classes, and the negative file contains the duals of 274 nonrealizable classes. Matrix row 456390 in the combined numbering represents the Perles class.

## Completeness

Deleting a point on a longest line leaves a rank-three simple nine-element parent. It has a line containing at least four points. We try every such parent and every qualifying flat. In each rank-two contraction at an old pivot, the position of a new point is a ray or an open sector of the old cyclic pencil. Taking compatible pencil states, with opposite signs at the two ends of each old pair, gives exactly the allowable extensions. For pairs spanning the same old flat, the rank-two pencil restrictions identify the same signed cocircuit up to its representative sign. The single-element extension theorem of Las Vergnas characterizes a localization by its restrictions to all rank-two contractions. In rank three these are exactly the contractions at the old points. See [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1). Ray/sector states exclude loops and parallels to old points. We require one old pair in the chosen flat to have zero bracket with the new label. The sign of the new column is immaterial.

For a connected simple projective type, a four-point frame fixes all four frame signs and then each remaining label's sign. The canonicalizer chooses a permutation-invariant set of ordered frames, orders labels within the sign signatures for those frames, and minimizes the complete chirotope. Equal minimizers give exactly the label automorphism orbits. The only disconnected rank-three type in this stratum is the nine-point near-pencil, with one orbit on the long line and one on the remaining point.

For an FMM rational model, intersect the long line with each old secant. Each distinct intersection and one rational point in each intervening projective interval suffice to obtain every placement in that model. All original 84 signs are checked in integer arithmetic; each trial supplies all 36 remaining signed determinants. A consistent suffix yields a rational witness. The single-matrix sweep supplies 328,412 rational classes. The 51,285-byte supplement supplies the remaining 178 rational witnesses, four quadratic witnesses, and 207 direct obstruction certificates containing 11,112 weighted Grassmann--Pluecker comparisons. Every explicit integer or quadratic witness is checked in its own labeling and the result is matched by canonical key. Each of the four witnesses over the real field Q(sqrt(5)) contains a signed nine-point deletion equal to the irrational Perles configuration. Hence none is rational.

Each nonrealizable class has its own biquadratic-final-polynomial certificate using the three-term Grassmann--Pluecker identity. In each certified row the magnitudes satisfy either an equality or a strict inequality according to the zero pattern. The positive integer weights balance every bracket exponent and at least one relation is strict, producing a contradiction. All 207 obstruction keys also match the 207 classes with longest flat five among the 420,713 previously certified specializations of the 242 uniform obstructions. An independent enumeration found 6,144 seed/flat occurrences of this size, of which 6,138 carried a surviving certificate.

Independent controls gave exactly 1,632,946, 22,750, 308, 16, and 8 raw extensions on designated flats of resulting sizes 5 through 9. A distinct cyclic-pencil canonicalizer independently checked all 328,801 projective representatives and all 3,282,345 marking orbits. The compact replay uses the three original archives and the bundled supplement. A separate count deleted the unrestricted marked point and applied Burnside averaging and inclusion-exclusion to its parent's longest flats. This gave 3,245,770, 36,206, 356, 11, and 2 abstract markings for the five strata, respectively.

