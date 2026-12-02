# Abstract incidence weight eight

The catalogue covers simple spanning ten-element projective rank-three oriented matroids, with relabelings, reorientations and reversal identified. For each rank-two flat of size m, add m−2 to obtain the incidence weight. A marking distinguishes one element. Chamber orbits correspond to acyclic affine order types.

Prepare a writable directory and run the following programs with the parent cache exported by order-type-identity. The argument HISTORIC is the signed-word export of ten-point-specializations. Compile AllDeletions.cs and Independent.cs as optimized native .NET executables (the latter takes records on standard input). The two signed catalogues inside CACHE are checked against LF-normalized original FMM digests. The census uses the signed algebra and contraction pencil enumerator from the frozen weight-nine replay. Set CENSUS_SIBLINGS to the directory containing forbidden-deletions and ten-point-order-types, or put this script directory beside both public packages.

    python prepare.py OUT 8 CACHE/positive-parents.txt CACHE/negative-parents.txt
    node --max-old-space-size=4096 census.cjs OUT
    AllDeletions.exe 9 CACHE/positive-parents.txt OUT/positive-counts.txt 0 999999 8
    AllDeletions.exe 9 CACHE/negative-parents.txt OUT/negative-counts.txt 0 999999 8
    node historical.cjs HISTORIC OUT/historic-keys.txt
    python -c "from pathlib import Path; Path('OUT/finished').touch()"
    python stream_frame.py OUT ./Independent.exe
    python summarize.py OUT CACHE REMARKING

The sentinel tells the frame checker that production has finished. The frame checker can also tail the growing signed catalogue until the sentinel appears.

Every child has a label of minimum incidence degree among its multiple lines. Deleting any label leaves rank three because the only exception is a near-pencil of weight seven. Reintroducing that point enlarges a pairwise-disjoint family of d old complete flats, where 0 ≤ d ≤ 4; each enlargement increases weight by one. Testing all minimum-degree label placements enumerates every child, with ties deduplicated by the full signed canonical key. A disconnected nine-parent has eight collinear points and one exterior point. All its ordinary pairs share the exterior label and intersect the eight-point line, so at most one old flat can be selected. Its weight is six, hence its extensions cannot enter weight eight.

The independent all-deletions pass allows every deleted label, across the complete positive and negative parent catalogues. If the pivot shares a selected old line with z further old points, it contributes 1/(1+z) for z>0. These contributions sum to the weight increment. Orbit-stabilizer gives a total signed extension mass of ten times the child's reciprocal projective group order. The frame and signed-circuit checker verifies each representative's group order and chamber counts independently. The streaming receipt pins the complete ordered class bytes. A historical membership certifies nonrealizability; absence requires separate geometric work.

Nine-point classifications are due to Fukuda, Miyata and Moriyama. This enumeration and audit were prepared with OpenAI Codex (GPT-6.2 Astra).
Full replay from a fresh output directory (use a Windows csc path and omit --runner on Windows):

    python replay.py --out OUT --cache CACHE --siblings SIBLING_ROOT --historical HISTORIC --csc mcs --runner mono

The verified catalogue contains 1,798,410 signed classes, 994 incidence patterns, 17,972,319 label markings and 67,173,844 chamber orbits. The reciprocal projective group mass is 35,936,293/20. The historical exclusions account for 35,776 classes, 357,396 markings and 1,346,454 chamber orbits. Every class passed the independent frame and signed-circuit check.
