# Three triple lines forming a path on ten projective points

The three collinear triples are supported on lines A, B and C. Lines A and B share one labelled point, and B and C share a different labelled point. The sets of labels on A and C are disjoint. Thus B has a unique private labelled point. Projective types identify signed label permutations up to reorientation. The affine nine-line counts mark one projective label as the horizon.

| Sector | Projective types | Affine marking orbits |
|---|---:|---:|
| Abstract | 8,009,325 | 80,087,462 |
| Rationally realizable | 7,992,183 | 79,916,134 |
| Nonrealizable over the reals | 17,142 | 171,328 |

Four reconstruction passes produced integer witnesses for 7,933,494, 58,556, 132 and one projective class. The independent checker matched all 959,061,960 signed determinants. Per-pass output hashes appear in `coordinate-reference.json`.

## Counting

Deleting the private label of B leaves a nine-point parent with two disjoint triples. Conversely, in each such parent, choose one point from each triple. Add the new point on the join of the chosen pair with all 35 other new brackets nonzero. Its unique role persists, so two parent classes cannot yield the same projective child. All signs occur among the simultaneous compatible rank-two contraction pencils; this is the localization characterization of one-element extensions. The nine-point source catalog and signed automorphisms come from the Fukuda–Miyata–Moriyama classification and the companion abstract census replay. [FMM classification](https://arxiv.org/abs/1204.0645) · [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

The geometry-specific counter minimizes the extension's zero and positive bit masks over parent automorphisms and reversal of the new element. The stabilizing label permutations, extended by fixing the distinguished new element, give both the projective group order and the affine marking orbits. A separate pencil enumerator checks all three per-parent counts by Burnside's formula. For a signed parent automorphism fixing the suffix up to reversal, the fixed-mark multiplicity equals one plus the number of fixed old labels. Summing these terms over all group elements and fixed suffixes and dividing by the size of the parent group gives the marking count.

| Nine-point parents | Parents | Signed extensions | Projective types | Affine markings |
|---|---:|---:|---:|---:|
| Realizable | 20,609 | 8,055,198 | 8,008,363 | 80,077,842 |
| Nonrealizable | 3 | 962 | 962 | 9,620 |
| Total | 20,612 | 8,056,160 | 8,009,325 | 80,087,462 |

## Exact exclusions

The companion three-triple obstruction computation supplies 17,142 distinct path classes with 171,328 markings and direct biquadratic-final-polynomial contradictions. To identify a forbidden representative in the census, delete the private point, put either of its two outer triples at infinity, choose an anchor, order the other two horizon labels and try both directions of the anchor pencil. Normalize the resulting 24 orders by a four-point frame. The minimum ternary signed word identifies a unique catalog parent. Each pair of minimizing frames gives a signed isomorphism transporting the extension suffix to its catalog labeling; take the minimum over catalog frame ties and reversal of the new element. Every forbidden key occurs exactly once with the expected number of markings. All 962 children of the three nonrealizable parents are covered. The remaining 16,180 exclusions belong to realizable parents.

The complementary stream contains 7,992,183 projective types and 79,916,134 affine markings. Of these projective types 7,990,759 have trivial automorphism group and 1,424 have group order two. Its sum of reciprocal group orders is 7,991,471.

## Integer reconstruction

Choose a point u where two triples meet and a private point v on the other outer line. The line through u and v becomes the line at infinity. Every triple contains exactly one of these two directions, and there are eight finite points. The signs at infinity give two ties in one coordinate order and one tie in the other. The 56 finite triples are all strict. There are four choices of the unordered pair and two assignments to the coordinate axes.

Fix integer abscissae in their prescribed order. Parameterize ordinates by positive gaps between successive distinct levels. Each of the 56 oriented determinant inequalities is now linear in these gaps. Any strict feasible solution can be scaled until each prescribed gap and oriented linear form is at least one. Trial abscissae and floating-point phase-I simplex only propose witnesses. The solver rounds and scales its proposals, restores vector orientations and checks all 120 determinant signs exactly. A separate program rereads every saved integer witness and verifies all 120 signs and the complementary list of pending records. The construction uses only the target signs.

OpenAI Codex with GPT-6.2 Astra researchers developed the census, solver and independent checks. The original source signs are due to Fukuda, Miyata and Moriyama.

## Reproduce

The input directory is the companion abstract nine-point census cache containing `positive-parents.txt`, `negative-parents.txt` and their two matching signed action files. The obstruction input is the `path.jsonl` output of the companion three-triple certified-seed projection. The replay verifies its SHA-256, independently counts every catalog parent, checks the signed identifier and marking of every exclusion and verifies the SHA-256 of the entire eligible stream before running coordinate reconstruction.

```sh
python replay.py --catalogue catalogue-cache --seeds path.jsonl --cache new-output-cache --csc csc
```

This requires Python 3.10+, Node.js 18+ and a C# compiler with System.Numerics. For Mono, use `--csc mcs --mono`. The output cache holds binary census and witness streams; allow two gigabytes of free space.

To start from the original FMM archives and pinned 242 uniform certificates, use `prepare_inputs.py` with the companion abstract census, three-triple projection, proof-checker, and generic canonicalizer sources. This authenticates the two sign archives, regenerates signed group actions for the relevant parents in catalog order, verifies every uniform certificate and regenerates the signed path obstructions. Then use `inputs/catalogue` and `inputs/seeds/path.jsonl` in the replay command above.

```sh
python prepare_inputs.py --positive r_n9r3.zip --negative n_n9r6.zip --seed-proofs seed-proofs.jsonl.gz --abstract-package /path/to/abstract-census --three-obstructions /path/to/three_obstructions.py --proof-code /path/to/proof-checker --canonicalizer /path/to/canonical.cjs --out inputs
```
