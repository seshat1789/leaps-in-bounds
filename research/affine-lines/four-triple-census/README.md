# Four dependent triples on ten projective points

This census covers simple rank-three projective types whose four dependent triples are the four distinct three-point flats. Their incidence sets share at most one label pairwise. The case where the four dependent triples are the four subsets of a **single four-point flat** has its own census. A choice of a projective label as horizon, up to the projective automorphism group, gives an affine nine-line type.

The 14 incidence shapes contain **20,392,028 abstract projective types** with **203,888,619 marking orbits**. Their reciprocal projective group orders sum to 122,328,905/6. The companion certified-seed projection excludes **63,322** projective types and **632,800** markings, with mass 63,272. This leaves 20,328,706 projective types, 203,255,819 markings, and mass 121,949,273/6 for coordinate testing. This package certifies the abstract enumeration and the exact signed join to the companion exclusions.

## Reproduce

Supply the original [FMM realizable nine-point archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip), [FMM nonrealizable dual archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip), and the companion four-triple obstruction computation’s folder of 14 JSONL projections from the certified uniform seeds. The replay authenticates both catalog archives, regenerates signed parent actions and all four-triple incidence groups, independently re-encodes all projected obstructions, and checks every shape against `complete.json`.

```sh
python replay.py --positive r_n9r3.zip --negative n_n9r6.zip --projections projected --cache new-output-cache --csc csc
```

Use Python 3.10+, Node.js 18+, and the C# compiler for .NET Framework. Mono can be selected with `--csc mcs --mono`. The output contains one lexicographically sorted signed stream per shape in `catalogue/` and its complement after certified exclusions in `eligible/`. Each record uses 17 bytes. The first 15 pack the positive signs of the 120 triples in colex order with most significant bit first per byte. The shape identifies the four zero positions; the remaining unset bits mean negative. The last two bytes give the marking count and automorphism group order.

## Incidence shapes and distinguished labels

Treat the four rich lines as a four-element set. Associate each point with its four-bit subset of incident lines. Two lines have at most one common point, so distinct subsets of size at least two associated with points intersect in at most one line. The line size fixes the number of degree-one points of each kind; add points of degree zero until there are ten. Minimizing the sorted list of ten masks over permutations of the four lines gives a complete incidence invariant. The ten hexadecimal digits of each shape name are these masks. `shapes.py` generates all 14 possibilities by these conditions.

Every incidence automorphism permutes the four lines and then permutes the points having identical masks. All such permutations that preserve the incidence list are valid. Among maximum-degree labels select a smallest orbit O of this full incidence group, breaking ties by the least sorted orbit in the canonical labeling. Its vertices have degree two, three or four. Deleting any one leaves a nine-point parent with two, one or zero dependent triples, respectively. All 106,914 realizable and 19 nonrealizable parents of these three kinds are included from the [Fukuda–Miyata–Moriyama classification](https://arxiv.org/abs/1204.0645).

## Extending and deduplicating

Choose one rank-two sector or ray in every old contraction, imposing agreement on signs of common entries. Half of the states at the first pivot identify the two orientations of the new element. By the rank-three specialization of the localization criterion these compatible choices give the projective one-element extensions. Keep exactly enough new zero brackets to reach four. Requiring at most one zero partner at a given old pivot makes the new rich lines distinct, and a new pair already on a rich old line is disallowed. Recover the incidence shape and retain the new label only when it lies in O. Minimize its signed suffix over the signed automorphism group of the nine-point deletion. This gives one representative of each rooted extension with that catalog parent. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

To forget the root without duplicating output, first identify the incidence pattern with a fixed shape template. For each permutation in its incidence group, the sign vector may be reoriented at the ten labels. Flipping label i toggles precisely the nonzero triples containing i. Choose ten linearly independent nonzero triple incidence vectors over GF(2); the implementation checks rank ten for every template. Thus exactly one reorientation makes the ten chosen pivot brackets positive. In rank three an overall sign reversal is also a reorientation, obtained by flipping all ten labels. Minimize the remaining normalized bracket signs over incidence permutations. The resulting signed word is a complete projective key.

Fix a representative vertex a of O in the template. Emit a rooted occurrence only when some minimum sends a to its distinguished label. The distinguished labels that can pass this test form exactly one orbit of the true projective automorphism group, since any two minima differ by a projective automorphism. The preceding rooted quotient therefore emits the unmarked type exactly once. The number of minimizing permutations gives the group order; their induced label orbits give the exact marking count. The final global sort verifies that no positive- and negative-parent batches contributed the same signed key, even with different metadata.

## Independent checks

For each template, divide each parent's raw signed extension count by its projective group order and sum. This mass equals |O| times the sum of reciprocal child group orders, by orbit–stabilizer on choices of the distinguished label. The replay checks this equality separately in all 14 sectors. Independent deletion calculations matched total marking counts and reciprocal masses for every shape, as well as unmarked counts for the ten shapes admitting an independent unique-deletion calculation.

The generic four-point-frame canonicalizer independently checked 700 sampled types and their marking counts. Random signed permutations of all ten labels reproduced identical normalized keys, marking counts and group orders on the same sample. All 63,322 independent seed keys matched the packed classes and their markings, with their projective group orders recomputed during the join.

The nine-label classification is due to Fukuda, Miyata and Moriyama. OpenAI Codex with GPT-6.2 Astra researchers developed the four-triple shape census, canonicalization, and checks. The original seed signs and multiplicative obstruction certificates are credited in the companion obstruction package.
