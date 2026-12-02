# Ten-point configurations of incidence weight nine

A maximal line through at least three points contributes its cardinality minus two to the incidence weight. The abstract input enumerates all simple spanning ten-point projective configurations of weight nine up to relabeling and reorientation. The field receipt counts each signed projective class, its inequivalent choices of a marked point and its inequivalent affine chambers.

Among the 359,969 signed projective types, **346,514 have integer homogeneous realizations** and the remaining **13,455 are nonrealizable**. Every real signed type in this sector therefore occurs over the rationals.

| Field status | Projective types | Marking orbits | Chamber orbits |
|---|---:|---:|---:|
| Rational | 346,514 | 3,460,567 | 12,520,737 |
| Nonrealizable | 13,455 | 134,287 | 490,743 |
| Total | 359,969 | 3,594,854 | 13,011,480 |

## Verify the field receipt

Replay the weight-nine abstract census and its historical obstruction join. Supply the output directory containing `classes.jsonl` and `historic-keys.txt`. From this directory run

```sh
python replay.py --abstract ../weight-nine/out
```

Each row of `coordinates.txt.gz` gives ten homogeneous integer columns. Rows follow the lexicographically sorted signed keys remaining after historical exclusions. This order saves the space of repeating each key. The checker verifies the exact row count. It recomputes all 120 ordered determinant signs with unbounded integers and compares them directly to the signed catalogue word in the catalogue labeling. The marker and chamber multiplicities come from that same signed catalogue. The checker verifies the weight independently, checks that the rational witnesses and historical nonrealizability proofs have disjoint keys, and compares the totals and sorted record digests with `reference.json`. The certificates are compressed ASCII with LF line endings and require only the Python standard library.

The construction began with rational nine-point models and inserted a tenth point into the cells formed by their secants. Changing the deleted point supplied additional witnesses. For the residual incidence patterns, a projective frame and three free rational parameters gave polynomial homogeneous coordinates. We sampled open parameter intervals separated by determinant roots, retained candidates that realized the requested signed type and aligned their labels and column signs to the abstract catalogue. Two configurations with a free tenth point and a nine-point nine-triple core used rational parametrizations of the core. All field claims for witnessed classes follow directly from the integer columns. The historical exclusions and the completeness of the abstract input are separate prerequisites. [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645)


To export the validated signed catalogue for aggregation, append `--output classified.jsonl`. Each source row retains its order, chirotope and orbit fields, with the additional field `field` set to `rational` or `nonreal`.
