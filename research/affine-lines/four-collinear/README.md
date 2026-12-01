# Nine-line types with a single fourfold projective intersection

Consider simple rank-three projective configurations of ten points in which exactly four are collinear and every triple outside that four-point line is independent. The four triples on the long line are the only zero determinants. In the dual line arrangement the incidence pattern is one fourfold intersection and all other intersections are double. Distinguishing a line as the horizon gives an affine type on nine lines.

| | Projective types | Affine markings | Sum of reciprocal automorphism orders |
|:---|---:|---:|---:|
| Abstract | 183,808 | 1,832,987 | 366,255/2 |
| Rational | 183,709 | 1,832,014 | 183,031 |
| Nonrealizable | 99 | 973 | 193/2 |

Integer witnesses cover every real type, so the real and rational counts coincide. Of the rational classes, 182,365 have trivial automorphism group, 1,320 have group order two and 24 have order four. Independent integer arithmetic checks all 22,045,080 determinant signs in their witnesses.

## Reproduction

Use Python 3.10+ and Node.js 18+, with assertions enabled, and a C# compiler with System.Numerics. Supply the seed-proofs.jsonl.gz distributed with the one-triple package.

    python replay.py --cache cache --seeds seed-proofs.jsonl.gz --positive r_n9r3.zip --negative n_n9r6.zip --csc csc

On Linux with Mono use --csc mcs --runner mono. Add --independent-groups to verify distinctness, marking counts and stabilizer orders with a second canonicalization using outside points. Omit the two archive options to download the pinned [positive sign archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [negative dual sign archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) accompanying the [Fukuda--Miyata--Moriyama classification](https://arxiv.org/abs/1204.0645). The replay verifies all three input hashes, verifies the seed proofs, constructs the abstract census and signed obstruction set, and checks their sorted stream hashes. It builds integer coordinates and verifies their signs without any coordinate archive.

## Abstract classification

Deleting any point on the four-point line leaves a rank-three nine-element parent with one zero bracket. The FMM catalogues have 27,696 such realizable parents and four such nonrealizable parents. Extend each parent on its unique three-point line, requiring precisely the three new zero brackets on pairs of that line. Compatible ray/sector states in the old rank-two contractions enumerate the allowable single-element extensions by the localization theorem of Las Vergnas. An independent C# implementation counted exactly the same raw extensions for every parent: 736,338 positive-parent occurrences and 103 negative-parent occurrences. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

The long line is unique. Its four labels have a cyclic projective order up to rotation and reversal. The contraction at its first label orders the other six points, with the long line marking a cut and the two orientations still possible. These eight choices on the long line and two exterior orders give sixteen label orders. For each, the first two points on the line and the first two outside the line form a projective frame. It determines the column signs used in the normalized chirotope. The least complete chirotope is a projective class key; equal minima give the marking orbits and the group order. A second canonicalizer takes each outside point as pivot, orders all nine other labels by its pencil, and minimizes over cuts and orientations independently. In the sorted binary streams each 16-byte record consists of 15 big-endian sign-bit bytes and one marking-count byte. The first four colex triples have sign zero, and each other bit identifies a positive (1) or negative (0) determinant.

## Obstructions and integer witnesses

For each of 242 certified uniform nonrealizable ten-point words, zero the four brackets of a candidate long line. At each pivot on that line test the three-term bracket relations with two other labels on the line and two outside it. The two surviving matching products must have opposite signs. All other affected relations have all three products zero. Of 454 valid seed/flat occurrences, 449 retain a direct contradiction in the supplied seed proof: every compared bracket stays nonzero and at least one relation remains strict. These give 99 distinct projective classes. Each of the remaining five occurrences has the same projective key as one already certified. No inference from a failed certificate is needed.

For the coordinate construction, choose a point of the four-point line as the x-axis direction at infinity and an outside point as the y-axis direction. The remaining eight points are finite. The three finite points on the long line now have equal ordinates; all other ordinates, and all eight abscissae, are distinct. Signs of the contractions fix the two coordinate orders. Choose integer abscissae in that order. The six distinct ordinate levels give five positive adjacent gaps after quotienting out translation. The other 55 finite-triple signs are strict homogeneous linear inequalities in those gaps. The phase-I solver tries different abscissa gaps and 24 choices of axis points. A numerical solution is rounded to integer ordinates; the independent checker accepts only the 120 exact input signs, including the four zeros. The reference passes found 182,939 realizations, then 768, then the final two.

The computations and software were produced with OpenAI GPT-6.2 Astra.
