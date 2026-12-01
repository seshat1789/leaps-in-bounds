# Two four-point flats on ten points

The census covers simple rank-three projective types on ten labels with precisely two four-point flats and no other dependent triples. Two distinct projective lines always intersect; “disjoint” below means that their two sets of four **labelled points** are disjoint. A marking is an orbit of a label under projective automorphisms, giving an affine nine-line type after projective duality.

| Label intersection | Abstract projective | Rational projective | Nonreal projective | Abstract markings | Rational markings | Nonreal markings | Real projective mass |
|---|---:|---:|---:|---:|---:|---:|---:|
| Disjoint | 3,119 | 3,118 | 1 | 30,393 | 30,390 | 3 | 12,073/4 |
| One shared point | 31,011 | 30,999 | 12 | 309,002 | 308,886 | 116 | 30,861 |

## Reproduce from the source archives

Use Python 3.10 or later, Node.js 18 or later, and a C# compiler with System.Numerics. Supply the original Fukuda–Miyata–Moriyama [realizable rank-three archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip), [nonrealizable dual rank-six archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip), and the `seed-proofs.jsonl.gz` file from the companion one-triple package. Source hashes are checked before enumerating. No source coordinates, precomputed parent actions, or previously generated census streams are required.

```sh
python replay.py --positive r_n9r3.zip --negative n_n9r6.zip --seeds seed-proofs.jsonl.gz --cache new-output-cache --csc csc
```

For Mono, use `--csc mcs --mono`. The output directory holds all signed class records, independent parent counts, projective stabilizer orders, seed projections, coordinates, and the final receipt. `reference.json` records the certified expected counts and binary hashes. Coordinate text hashes also identify the reference platform's streams.

## Enumeration and projective equivalence

The disjoint case has two labels outside both four-point flats. The shared-point case has three. Deleting any one of these labels preserves the complete list of collinear triples. The nine-point FMM catalog supplies 23 realizable parents with disjoint flats and 307 realizable parents with intersecting flats. No nonrealizable parent has either incidence pattern. The negative archive is dualized by complementing each basis and applying its shuffle parity. [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645)

For each fixed parent, extend by a point lying on none of its secants. Choose open sectors in each old rank-two contraction and impose agreement of the signs shared by any two pencils. The resulting signed suffixes are the one-element extensions, up to antipodal choices for the new label, by the rank-three specialization of the localization criterion. Independent JavaScript and C# enumerators agree on every parent. They find 7,933 disjoint and 94,844 shared-point occurrences. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

A four-point-frame canonicalizer deduplicates all extensions across all possible deletions. The independent pencil canonicalizer anchors at an old point outside every collinear triple. Its nine directions are all distinct, so each pivot admits nine rotations and two reversals of its cyclic order. These orders are preserved as a set by every label isomorphism. In each ordering an independent four-point frame fixes vector signs. Equal minimal words induce precisely the projective automorphisms. This independently checks the partition, the number of marking orbits and the projective group order for every class.

A second identity uses the number u of possible deletions (two or three). Weight each parent’s raw signed extension count by the reciprocal of its automorphism group order. Each projective child is then counted with weight u/|Aut(child)|, by orbit–stabilizer applied to the possible deleted labels. The total weighted counts are 6,037 and 185,235/2. These equal u times the combined real and nonreal projective masses, respectively. Parent actions are recomputed from their signed words.

## Realizability

The replay verifies all 242 uniform seed contradictions in integer arithmetic. It considers the two proposed four-point flats of each seed and checks candidate block directions in the rank-two pencils. Set to zero the four brackets of each flat. A projected seed is used only if its canonical signed word actually occurs in the abstract census and its proof survives. For every excluded class, the replay verifies the original multiplicative bracket contradiction directly on the projected signed word, recalculating which inequalities remain strict. Every compared bracket is nonzero, at least one relation remains strict, and each bracket multiplicity cancels in the product. This checks the 13 exclusions without assuming a converse perturbation theorem for four-point-flat collapses.

For a remaining type, choose one private point from each four-point flat and make the two points the horizontal and vertical directions at infinity. Each of the two remaining triples of finite points now has a common ordinate or a common abscissa. These forced ties account for all finite zero brackets. Fix integer abscissae in the order specified by the signs and parameterize the ordinates by positive gaps between successive distinct levels. The strict finite determinant constraints become linear inequalities in those gaps. The phase-I solver proposes integer matrices by scaling and rounding feasible solutions. It accepts a matrix only after testing every determinant against its original signed word. An independent Python checker repeats all 120 determinant tests with arbitrary-precision integers and verifies the exact complementary unresolved stream. Every one of the 34,117 eligible classes has a rational witness, establishing exhaustiveness of the 13 excluded classes.

The original nine-point signs are due to Fukuda, Miyata and Moriyama. The one-triple package documents the source of the uniform seed signs and its freshly reconstructed proof weights. OpenAI Codex with GPT-6.2 Astra researchers developed these computations, the independent checks and the reproducible package.
