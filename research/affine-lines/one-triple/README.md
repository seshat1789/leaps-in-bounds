# Nine-line types with exactly one dependent triple

Of the 2,439,773 abstract projective types on ten points with exactly one collinear triple, 2,437,321 admit rational coordinates and 2,452 are nonrealizable. Their respective affine marking counts are 24,367,151 and 24,427. The real and rational counts coincide. Marking one of the ten labels up to automorphism gives the corresponding affine arrangement of nine lines. In the dual projective arrangement there is one triple intersection and all other intersections are double; the horizon is one of the ten lines.

## Enumeration

Delete any point of the sole triple. The remaining projective type on nine labels is uniform. There are 4,381 realizable and one nonrealizable uniform parents in the [Fukuda--Miyata--Moriyama classification](https://arxiv.org/abs/1204.0645). For every parent and every pair of its elements, place the new point on that pair's line, requiring every other new triple to be nonzero. Compatible ray/sector states in the old rank-two contractions enumerate the signed extensions, up to antipodal choices for the new label. The single-element extension theorem of Las Vergnas characterizes localizations by all rank-two contractions. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

There are 7,496,743 resulting signed extension occurrences. A separate C# implementation counted exactly the same total, including the contribution of the nonrealizable parent. The unmarked census gives 2,439,773 projective types. Their 24,391,578 marking orbits agree with an independent deletion census that deleted the unrestricted marked point.

For canonicalization choose the first label among the three points on the unique long line, then order the other two. The other seven points appear in its projective pencil in strict cyclic order. Cutting at the long line determines their order up to reversal. The six choices of ordered triple and two choices of orientation give twelve orders, closed under projective isomorphism. In each, a four-point frame fixes representative signs, and the remaining signs are determined by the first nonzero frame pair. The lexicographically minimal normalized chirotope is a complete key. Orders attaining the same minimum induce precisely the label identifications used to count marking orbits. A generic frame canonicalizer, random sign reversals and label permutations independently checked 1,000 sampled results. A separate deletion calculation counted 24,391,578 affine types directly by deleting the unrestricted marked point.

## Obstructions

The 242 uniform nonrealizable ten-element seed words were identified from the [finite-certificates archive](https://github.com/reuellee/finite-certificates/blob/8829eb38cd33b4e9355b09667efcbad5afedc83d/ai/omreal/certs_3_10_nonrealizable.jsonl). Their number is also the difference between the abstract and realizable uniform ten-element census in the FMM tables. The bundled proof weights were computed afresh by solving the nonnegative linear system balancing the multiplicities of each bracket, followed by exact integer kernel recovery. Their verifier checks the signed three-term Grassmann--Pluecker identities and balanced product of strict inequalities. This compact set of proofs needs no network input beyond the two nine-element sign archives.

For each seed, zero one bracket. At a pivot in that triple only the three-term relations involving the other two points of the triple can change. In those relations the two surviving products must have opposite signs. The valid 3,206 seed/triple choices give 2,452 different projective classes, or 24,427 marked types. A straight realization of any one would allow either sign for its sole zero bracket by a sufficiently small displacement of one incident point to either side. All other brackets retain their nonzero signs. One of those two outcomes is the certified nonrealizable seed, proving the coarsening is nonrealizable.

## Replay of the abstract census

Use Python 3.10+ and Node.js 18+ with assertions enabled.

    python replay.py --cache cache

To use local copies, add the paths of the two source archives.

    python replay.py --cache cache --positive r_n9r3.zip --negative n_n9r6.zip

The [positive sign archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [negative dual sign archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) are pinned by SHA-256. The replay verifies the seed certificates, recovers the forbidden classes, checks the census digest, and emits all-abstract.bin, all-forbidden.bin and all-eligible.bin. Each sorted record contains the 15-byte canonical key followed by a one-byte marking count. The first chirotope sign is zero. For the other 119 signs the corresponding bit, most significant first, distinguishes positive (1) from negative (0). The eligible stream contains every class outside the certified forbidden set.

## Rational realizations

Taking the long line for the line at infinity fixes its three points to three rational directions by a projective change of variables. Every other determinant condition on the seven finite points is strict. A nonempty realization space in this chart therefore contains rational coordinates. Verifying a witness consists of recomputing its original 120 determinant signs in exact arithmetic.

The companion coordinate construction found integer columns for every one of the 2,437,321 eligible classes. The independent integer audit compared every one of the 292,478,520 determinant signs with its canonical target. Consequently, in this ten-element stratum, a type is realizable if and only if both uniform resolutions of its unique triple are realizable. Both labeled resolutions are valid abstract types: restoring either sign leaves the two opposite surviving terms in each affected three-term relation. Every excluded type has a nonrealizable uniform resolution; all other types have a rational witness.
The complete replay has two normal entrypoints. After generating the three binary streams above, run the coordinate search and independent integer verifier using a C# compiler with System.Numerics:

    python realizations/replay.py --abstract cache/all-abstract.bin --eligible cache/all-eligible.bin --forbidden cache/all-forbidden.bin --cache cache/geometry --csc csc

On Linux with Mono use --csc mcs --runner mono. The frozen run generated and independently checked 2,437,321 integer witness matrices (93,699,740 packed bytes in 298 blocks). The sorted canonical inputs and counts are pinned by the two reference.json files. The [coordinate reproduction notes](realizations/README.md) describe the deterministic gap search, integer lift, exact checker and coordinate encoding. The computations and software were produced with OpenAI GPT-6.2 Astra.
