# Proper specializations of the 242 nonstretchable uniform ten-point types

Among the **421,027** distinct simple rank-three proper specializations of these 242 projective types, **420,713 are nonrealizable and 314 are realizable**. There are integer coordinates for 313 of the realizable classes. The remaining one contains a Perles deletion and has coordinates in the real field ℚ(√5). With a point distinguished, the nonrealizable classes have 4,203,429 marking orbits and the realizable classes have 2,848.

A specialization here keeps the ten distinct labelled projective points and the rank. It changes some formerly nonzero signed determinants to zero and preserves the other signs. Two projective types are equivalent up to permutation, reorientation of homogeneous columns and common sign. The table counts proper specializations, each with at least one collinear triple. The 242 starting types are uniform.

## Reproduce the classification

Use Python 3.11 or later and Node.js 18 or later. Keep this directory beside the [forbidden-deletions package](../forbidden-deletions/README.md). Download the [242 uniform certificates](https://raw.githubusercontent.com/reuellee/finite-certificates/8829eb38cd33b4e9355b09667efcbad5afedc83d/ai/omreal/certs_3_10_nonrealizable.jsonl) and the [Fukuda–Miyata–Moriyama archive of nonrealizable nine-point parents in dual rank six](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip). Run the following in this directory.

    python replay.py certs_3_10_nonrealizable.jsonl n_n9r6.zip

The replay checks both source hashes and all integer proof weights. It checks the signed determinants of all 314 coordinate witnesses and the signed Perles deletion. It enumerates the admissible flats, classifies every resulting word up to projective equivalence, and compares the totals and digest with `reference.json`. To verify the coordinates alone, run `python verify_witnesses.py`.

The uniform data are from the `reuellee/finite-certificates` project. Their SHA-256 is `f7285e0a360fe2a76d5a5ba3623519d2d103d0a473fcd8b39e514fc509e062b4`. Our checker verifies 19,025 weighted Grassmann–Plücker inequalities and distinguishes all 242 projective classes. The established catalogue counts are 312,356 abstract uniform ten-point types and 312,114 realizable ones. Their difference proves that these 242 certified classes exhaust the starting set. [Fukuda, Miyata and Moriyama, Tables 1–2](https://arxiv.org/abs/1204.0645) · [Bokowski, Richter and Sturmfels on final polynomials](https://doi.org/10.1007/BF02187794).

## Enumerating every possible incidence pattern

The maximal collinear sets of size at least three are the nonsimple lines of the point configuration. Two distinct such sets meet in at most one label. Conversely a collection of proper subsets of size at least three with that intersection property specifies a simple rank-three matroid: its lines are these subsets and the remaining pairs. All ten collinear would reduce the rank.

Consider a three-term Grassmann–Plücker relation with pivot p and four other labels. In a uniform starting type all three signed products are nonzero and exactly one has the minority sign. To insert a single flat F containing p, set the bracket of every triple on F to zero. If exactly two of the other four labels are in F, this kills their matching product; the two surviving products must have opposite signs. If three or four lie in F all three products vanish. With several flats through p their other labels form disjoint subsets. A 2+2 split kills the same matching product from both sides. A 3+1 or 4 split kills all three. Thus testing each flat individually and combining precisely the flats meeting pairwise in at most one label is necessary and sufficient. The resulting signed brackets satisfy the rank-three chirotope axioms. The program generates 1,773,066 labelled occurrences across the 242 seeds.

## Certifying nonrealizability

For a signed Grassmann–Plücker relation with all products present, the product with the minority sign has absolute value equal to the sum of the other two absolute products. Each input proof compares the large product with one smaller product and supplies a positive integer weight. The checker verifies the signs and verifies that the weighted products of the two sides contain each individual bracket with exactly the same exponent. A strict inequality between the identical products contradicts realizability. This proof survives a specialization whenever all brackets used on the two compared sides stay nonzero and at least one comparison stays strict. The third term may vanish in the other comparisons.

A second test starts with a hypothetically real realization and moves one point p a sufficiently small distance. For all vanishing brackets containing p, the first derivative for the ordered bracket (a,b,p) in direction v has sign det(a,b,v). The existing incident lines through p give a pencil of rays and sectors in the two-dimensional quotient by p. A direction near an old ray is represented by v = ±q ± δr for a point q on its boundary line, a point r transverse to that line and sufficiently small positive δ. These possibilities cover every open sector. A displacement is accepted only when all incident zero brackets acquire their prescribed uniform signs. A sufficiently small positive step preserves every old nonzero sign, and brackets omitting p stay unchanged. A sequence reaching the forbidden uniform seed rules out the starting realization.

The two tests certify 1,767,988 labelled occurrences. Quotienting by permutations and signed column choices and comparing with the coordinate witnesses settles all the remaining occurrences. Two implementations separately enumerated the admissible flats, tested the local motions, and counted the projective classes and marking orbits. Projective near-pencils have two marking orbits, according to whether the distinguished point is on their long line.

## Verifying the realizable types

The 314 examples in `witnesses.jsonl` use the same label order and signed bracket words as their target occurrences. The checker computes all 37,680 determinants. Quadratic coordinates are pairs (a,b) denoting a + b√5; arithmetic and sign comparisons use integers. The exceptional example has a nine-point deletion equal to the irrational Perles type after the stated signed permutation. Its two marking orbits require irrational coordinates. [Perles incidence proof](../perles-charts.md) · [FMM classification, Theorem 4.1](https://arxiv.org/abs/1204.0645).

## Consequence for nine straight affine lines

Among the nonrealizable classes here, 307,280 already have a nonrealizable nine-point deletion. The other **113,433** classes contribute **1,132,021** additional forbidden markings. Start from the exact 950,314,212 abstract affine types of nine pseudolines, replace the 3,113,660 uniform abstract types with the 3,111,341 realizable uniform types, and remove all 4,203,429 marked nonuniform obstructions. This gives the upper bound **946,108,464** for nine straight affine lines, including parallels and multiple intersections. The calculation leaves open the realizability of nonuniform projective types outside the specialization family. [Abstract marked census](../abstract-census/README.md) · [Nine-point minor census](../forbidden-deletions/README.md).

OpenAI Codex with GPT-6.2 Astra researchers prepared the specialization enumeration, obstruction checks and coordinate witnesses.
