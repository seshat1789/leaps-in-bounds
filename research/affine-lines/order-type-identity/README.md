# Chamber mass of rank-three abstract planar order types

An acyclic abstract order type is a simple rank-three oriented matroid admitting an all-positive tope, up to relabeling and reversal of the chirotope. Start with a projective type (a reorientation class). A projective tope is a pair of opposite chamber sign vectors. Reorienting its signs to be positive gives an acyclic order type. Two choices give the same unlabeled order type exactly when a projective signed automorphism carries one projective tope to the other. The [Finschi catalog of point configurations](https://finschi.com/math/om/?p=catpc) uses this convention, including degeneracies.

This package computes the identity contribution in Burnside’s formula at ten labels, the total connected projective mass, and all signed extensions having a nonidentity label symmetry with a fixed label. The remaining symmetry sectors and final orbit sum are treated by the companion symmetry census.

## Reproduce

Use the [eight-label Finschi projective catalogue](https://finschi.com/math/om/?p=catom&rank=3&card=8) saved as HTML together with the original [FMM realizable rank-three](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [nonrealizable dual rank-six](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) archives. The replay verifies both zip hashes and every normalized parent-sign checksum, dualizing by basis complementation and shuffle sign. It regenerates signed group actions, weighted extension data, and the fixed-label candidate streams.

```sh
python replay.py --eight om8.html --positive r_n9r3.zip --negative n_n9r6.zip --cache output --csc csc
```

Python 3.10+, Node.js 18+, and a .NET Framework C# compiler are sufficient. For Mono, add `--mono --csc mcs`. The two newline-delimited files `fixed-pos.txt` and `fixed-neg.txt` contain complete 120-entry signed chirotopes in colex order for the later symmetry join.

An independent optional check canonicalizes these parent-anchored streams with the companion generic four-point-frame module. It produces 50,812 distinct connected projective keys. The sorted 24-byte-key stream has SHA-256 `032f3a0d1d5baf27055e765c242cb885135a0a1e18074a5daf107ead07afbf91`.

```sh
node generic_fixed.cjs output /path/to/canonical.cjs
```

## Weighted identity

Let H(P) be the signed label-permutation group preserving the chirotope after a global choice of sign. Equivalently act on projective topes and identify the simultaneous sign change. For a connected rank-three type there is one signed projective action above each label automorphism. For the disconnected near-pencil there are two above each label permutation. The replay retains the full list and uses its size in the denominator.

For a simple projective arrangement P the number of chambers is

`F(P) = 1 + sum over rank-two flats L of (|L| − 1).`

This follows from the Euler characteristic of the real projective plane and counting incidences of line intervals. The same proof applies to pseudolines. Adjoining one pseudoline x increases this chamber number by the number D of distinct old intersections along x. In the dual point language these are the distinct directions from x to the old points. For an old point i, its pencil state gives z_i other old points j with bracket ijx zero. Consequently D = Σ_i 1/(1+z_i). The program accumulates this charge exactly with common scale 2,520 while enumerating compatible rank-two contraction rows. Fixing half the states at the first pencil quotients reversal of the new element. The signed suffixes are complete by the rank-three specialization of [Las Vergnas’s one-element extension criterion](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1).

For each fixed labeled representative P, every normalized suffix E contributes mass 1/|H(P)|, with chamber-weighted contribution (F(P)+D(E))/|H(P)|. Orbit–stabilizer on the signed action gives exactly the mass of all corresponding ten-point children with a selected label whose deletion has rank three. The new label’s sign lift is unique after its action on the parent is prescribed, since some new bracket is nonzero. Thus this counts each connected n-point child with total weight n/|H(C)|, also when a deletion parent is disconnected.

The unique disconnected child N consists of a line with n−1 labeled points and a coloop. The main-line labels have dihedral projective permutation group of order 2(n−1), and the coloop gives an extra independent sign reversal. Hence |H(N)| = 4(n−1), F(N) = 2(n−1). Deleting the coloop gives rank two; each of the other n−1 deletions has rank three. Removing the disconnected contribution therefore subtracts 1/4 from marked mass and (n−1)/2 from marked chamber mass. Divide the remainder by n to obtain the connected sum. The near-pencil contributes exactly one acyclic type separately.

| Sector | Nine labels | Ten labels |
|---|---:|---:|
| Connected projective mass | 66,089,015/144 | 17,104,548,943/180 |
| Connected chamber identity | 2,201,366,819/144 | 354,687,766,157/90 |

Using the catalog's 95,052,532 projective ten-point classes, the sum of 1−1/|H(C)| over connected classes is 4,906,637/180. This provides a numerical completeness test for a catalogue of symmetric types: after signed deduplication this mass is attained exactly when every symmetric connected class is present.

## Independent point–flat incidence identity

A second computation evaluates F(C) directly from point–flat incidences. In the Euler formula a flat L of size k contributes k−1. Distribute this contribution evenly over its k points. If x is the designated point, its share of a flat is (k−1)/k. Summing 1/k over the k−1 old points of L gives exactly this share. The line through x and an old point i has k = 2+z_i, where z_i counts the other old labels whose triple with i and x has sign zero.

The independent enumerator records integer histograms of incidences for every k. For each recursive choice of a pencil row, it adds the number of compatible completions of the remaining pencils to the corresponding size bin. At the final pivot it counts choices by intersecting bit masks. It reverses the search tie order and the pivot used to select antipodes. For every parent the histogram sums to the number of old points times the normalized extension count. Each size-k bin is also divisible by k−1. No chamber count or chamber increment is needed in this accumulation.

Weight the bins by 1/(k |H(P)|). Summing over the rank-three deletions of a connected C counts precisely (F(C)−1)/|H(C)|. The admissible near-pencil marks are the n−1 main-line labels. Each such mark contributes (n−2)/(n−1) at the main flat and 1/2 at its join with the coloop, so their total weighted contribution is (n−2)/(4(n−1))+1/8. Subtract this and add the connected projective mass to recover the connected chamber identity.

```sh
python flag_identity.py --catalogue-cache output --cache flag-output --csc csc
```

The reference receipt preserves the per-size rational terms and SHA-256 of every normalized parent histogram stream.

## Lower-order checks and fixed-label symmetries

The direct nine-point control recomputes all projective topes for every class with a nontrivial signed action. At each rank-two flat choose a signed cocircuit, resolving its zero coordinates by a signed adjacent pencil direction; the last zero can have either sign. Trying its incident pencil lines gives exactly the chambers touching the projective vertex. Every chamber touches a vertex. The implementation verifies the Euler count, action closure, and Burnside divisibility. Trivial groups contribute F(P) directly. The resulting 122,508 eight-point and 15,296,266 nine-point acyclic types agree with the point-configuration catalog. At nine labels the direct eight-parent extension identity also matches the independent sum over all nine-point projective classes.

For a connected child, a nonidentity projective permutation fixing x restricts to a nonidentity permutation of the rank-three deletion P. Conversely, a signed action of P fixing a normalized extension suffix up to its antipode lifts to a child action fixing x. Both signed lifts are tested when P is the near-pencil. The 4,056 positive and 32 negative symmetric nine-parents give 127,609 and 435 signed child occurrences after omitting eight disconnected near-pencil occurrences. Cases with different choices of a fixed label can encode the same unmarked projective type, so the companion census deduplicates these words projectively.

The original catalogues are due to Finschi and to Fukuda, Miyata and Moriyama. OpenAI Codex with GPT-6.2 Astra researchers developed these computations and checks.
