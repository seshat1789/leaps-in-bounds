# Ten-point configurations of incidence weight eight

The incidence weight is the sum of `m−2` over maximal lines through `m≥3` points. A signed class identifies relabelings and independent reorientations of a rank-three chirotope. The field receipt assigns each class in the weight-eight abstract census a rational realization or a verified historical obstruction. Marking orbits count inequivalent distinguished labels. Chamber orbits count inequivalent ways to obtain an affine point order type.

Of the **1,798,410 signed projective types** at incidence weight eight, **1,762,634 admit integer homogeneous realizations**. Historical nonrealizability proofs cover the remaining 35,776. Every real signed type at this weight therefore has a rational realization.

| Field status | Projective types | Marking orbits | Chamber orbits |
|---|---:|---:|---:|
| Rational | 1,762,634 | 17,614,923 | 65,827,390 |
| Nonrealizable | 35,776 | 357,396 | 1,346,454 |
| Total | 1,798,410 | 17,972,319 | 67,173,844 |

## Verify the field receipt

First replay the signed incidence-weight census for weight eight, including the historical obstruction join. With its `classes.jsonl` and `historic-keys.txt` in the same directory, run the following command using Python 3.10 or later.

```sh
python replay.py --abstract ../weight-eight/out
```

Append `--output classified.jsonl` for the verified signed catalogue with an additional `field` value of `rational` or `nonreal`. Each historical key is accompanied by its marking count. The checker validates this count against the signed catalogue and uses the separately reproduced historical obstruction proofs for nonrealizability.

Each rational witness gives ten homogeneous integer columns in the label order of its signed catalogue word. The checker recomputes all 120 determinant signs exactly, verifies the incidence weight, and checks each class and orbit count against the field reference. The implementation uses bounded memory and temporary storage for a partition of the input catalogue. The eight compressed coordinate parts have independent SHA-256 digests and row counts.

To recover the row order within these files, group signed keys by the first byte of SHA-256 of their ASCII representation modulo 64. Visit buckets in numerical order, sort their keys lexicographically, and omit historical exclusions. Each consecutive group of eight buckets occupies one compressed part. This eliminates repeated signed keys from the stored matrices.

## Witness construction

The first pass inserted a tenth point into the arrangement of secants of archived rational nine-point models. Alternative deletions supplied more witnesses. We chose projective frames for the residual incidence patterns, expressing the coordinates using four rational parameters. Factoring their bracket polynomials reduces a target chirotope to a binary linear system for the factor signs and the column reorientations. Rational samples of sign-compatible fibers and direct solutions of the strict polynomial inequalities furnished candidate coordinates. Alternative projective frames simplified several hard instances. We aligned the final integer matrices to the signed catalogue and verified their determinants in JavaScript and Python.

The independently reproduced abstract input supplies the signed universe, historical proofs, and marking and chamber multiplicities. [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645)


The source replay produced LF-normalized SHA-256 `2fef15d5239d465598e5eab3d75c23d848c76b372f4d85ccde3909785a21900c` for `classes.jsonl` and `c9ab5065bf632c860ae8b0d7bab8c7652863b6c80fd6bb42e494a7f68f1f4d23` for `historic-keys.txt`. The latter contains exactly 35,776 signed keys and marking counts.
