# Refined bounds for nine to twelve real affine lines

The type of an affine arrangement is determined by the signed rank-three projective configuration with one distinguished element, up to relabeling and reorientation. The counts here are lower bounds on the number of such real types. The parallel rank-two family contributes its single type separately.

| Affine lines | Certified lower bound |
|---:|---:|
| 9 | 868,501,384 |
| 10 | 229,638,889,382 |
| 11 | 75,525,795,717,106 |
| 12 | 29,552,496,860,410,836 |

## Replay

Run Python 3.11 or later with an empty scratch directory. The standard library suffices. The input folder contains the baseline incidence masses, compact re-marking observations, the certified replacement strata and the independent reference.

    python replay.py --cache ./local-scratch

The program recomputes the original geometry once on one core. The first run typically takes 8–15 minutes. Its local SQLite checkpoint takes about 32 MB. To recompute the nine-line source observations from the complete prior re-marking replay, append `--remark-cache /path/to/remark-cache`. To replay the long-flat reciprocal masses directly from all signed classes, run the following command using Node 18 or later.

    python check_long.py ../long-flat/canonical.cjs /path/to/sorted-classes.txt

For an independent aggregation using the original geometry and endpoint implementation, run

    python lift.py ./local-scratch/updated-masses.tsv --output ./local-scratch/original-lift.json

The original program's strongestLower vector should equal the final three entries of reference.json's lower vector. Use a fresh scratch directory if you change the geometry or baseline table. Only use checkpoint files generated locally by this package.

## Sources and disjointness

The base row is the 826,986,303 nine-line lower bound from the re-marking calculation. Its 4,905 ten-point incidence shapes have reciprocal signed-automorphism masses in baseline-masses.tsv, SHA-256 8f6c3eb590735454516463f2ba8aeeb6e6c70a5ad1a2c0ad218beecdc9147a80. The general-position input is already exact at ten and eleven projective points. The existing lift computes 109,808 child buckets. Source researchers used the nine-point FMM sign classification. [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645)

For the exact input strata, shape-inputs.json names the corresponding sibling source package. [One triple](../one-triple/) · [Two disjoint triples](../two-disjoint/) · [Centered triples](../centered-triples/) · [Three disjoint triples](../three-disjoint/) · [Triangle](../three-triangle/) · [Mixed](../three-mixed/) · [Path](../three-path/) · [Four collinear](../four-collinear/)

At up to three collinear triples the lines form a linear triple hypergraph. Four points on one line would already give four zero triples. Three edges have five possible patterns. For three distinct pairwise intersections there is a triangle, while a common intersection gives the centered pattern. Exactly two, one or zero intersecting pairs give the path, mixed or disjoint pattern. The degree sequence distinguishes every one. Four triples with exactly four nonisolated labels of degree three must be all four triples on those labels, hence precisely the sole four-collinear shape. No five-point flat can occur, as it would require ten zero triples. Four centered triples also have a unique degree profile: the central vertex belongs to all four edges and every other nonisolated vertex has degree one.

For each selected degree bucket and distinguished-point degree, degree-observations.json records the raw observed reciprocal mass scaled by 144, the direct known marking count, and the previous exact-incidence re-marking lower bound. If a distinguished degree has k vertices and the largest observed per-point reciprocal mass is m, the original lower for that degree is the greater of the listed counts and ceil(km). The original coarse and incidence sums reproduce the entire published nine-line lower, so omission of the optional intermediate refinement changes no degree-bucket maximum. The Perles contributions have more old zero triples and the long-flat family has at least ten, hence neither contributes to these rows. The new nine-line bound subtracts each original degree subtotal once, then adds its confirmed exact marked census.

For the ten-point lift inputs, the implementation derives the canonical incidence code from the listed triples and recomputes each exact reciprocal mass as the sum of count/order over the signed label-group histogram. For each of 316 connected shapes with a line of size at least five, long-masses.tsv gives that same sum grouped by shape from the [complete long-flat classification](../long-flat/). The disconnected near-pencil is omitted from this change. Its additional component reorientation would require separate treatment. The mass of any one shape is replaced only once, and the program checks monotonicity.

The sparse transfer reuses the audited incidence geometry from the previous lift. A parent contributes the guaranteed number of new-point positions for each child bucket and distinguished color, weighted by its reciprocal group mass. Dividing a color observation by its multiplicity lower-bounds the child's unmarked mass. Take the largest such fraction; color-specific marking counts are ceilings of mass times multiplicity. For eleven- and twelve-line arrangements, compare all disjoint constructions in full: ordered distinct point placements, one isolated point followed by re-marking, and repeated isolated-point extensions. The independent endpoint arithmetic in aggregate.py reproduces the six original branches before applying replacements. The source group and incidence calculations operate on projective types; the affine totals count distinguishable horizon choices.

Original aggregation, independent checks and research by OpenAI Codex with GPT-6.2 Astra researchers.


The [incidence geometry proof](geometry.md) details the strata counts and their conversion to the affine bounds. The [uniform-resolution argument](resolutions.md) gives the finite classification consequence for zero to three dependent triples. The verified table of 4,905 updated rational masses has SHA-256 5e9aadd06e5d73ebdc8d74c5fdc203fb622b997c43d3d9573ace9d40c76377c9. A complete direct-branch verification is available with `python direct_check.py ./local-scratch`.
