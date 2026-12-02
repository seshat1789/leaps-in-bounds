# Ten-point configurations of incidence weight ten

For ten distinct spanning projective points, give each maximal line containing m≥3 points weight m−2. Among all 45,106 signed projective types whose weights sum to ten, exactly **41,687 have rational realizations**. A further **37 are realizable over the reals but require irrational coordinates**, and all 37 have a Perles deletion. The other **3,382 are nonrealizable**.

| Field status | Projective types | Marking orbits | Chamber orbits |
|---|---:|---:|---:|
| Rational | 41,687 | 414,980 | 1,450,030 |
| Real irrational | 37 | 338 | 1,175 |
| Nonrealizable | 3,382 | 33,640 | 118,928 |
| **Complete abstract sector** | **45,106** | **448,958** | **1,570,133** |

A marking distinguishes one projective label, with equivalent labels counted once. Chamber orbits give order types of ten affine points, identifying relabeling and reflection. In particular 41,724 real projective classes contribute 415,318 markings and 1,451,205 chamber orbits.

## Replay

First reproduce the weight-ten abstract census, including its join with the historical nonrealizability proofs, and the Perles extension classification. Run the following in this directory using Python 3.10 or later. The abstract directory must contain classes.jsonl and joins.json. The Perles input is the geometry/reference.json containing the 111 real Perles extension keys. Output of the full classified table is optional.

    python replay.py --abstract /path/to/weight-ten-output --perles /path/to/perles-extensions/geometry/reference.json --output classified.jsonl

The supplied integer-matrices.txt.gz contains a signed projective key and 30 integer coordinates per row. Ten consecutive triples form its homogeneous point columns, already ordered and signed as in the abstract catalogue. The replay evaluates all 5,002,440 determinants in Python integer arithmetic. Each of the 41,687 resulting 120-sign words must equal its exact catalogue entry. The check requires neither a canonicalizer nor numerical tolerances. It independently verifies the incidence weight of every entry and matches the four field and total counts through disjoint signed keys and the per-field sorted record digests in reference.json.

The 37 keys in the previously certified real Perles set cannot have rational coordinates because a rational realization restricts to a rational realization of its nine-point deletion. The verified historical exclusions give the remaining 3,382 signed keys. Exact equality with the complete abstract sector proves completeness, including realizability decisions. The two inputs provide the abstract enumeration, signed marking and chamber multiplicities, and the prior field and obstruction proofs. [Perles geometry](../perles-extensions/geometry/README.md) · [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645)

## Where the witnesses came from

The searches used the original rational nine-point coordinate models and secant extensions with different choices of the deleted label. Free two-parameter charts supplied representatives by cutting the real parameter plane along determinant zero curves. When three parameters were needed, substituting a linear incidence equation reduced several charts to two dimensions. Small rational fibers, quadratic Vieta involutions and explicit multiples on elliptic-curve fibers supplied the difficult signed witnesses. The compact replay checks the final matrices directly.

Four difficult unsigned shapes are classical ten-point, ten-line configurations with three incident lines through each point. Sink's corrected Theorem 1.1 establishes analytic density for the configurations covered there and explicitly excludes L_X from that analytic-density claim. The Zariski-density statement for L_X alone does not determine the realizability field of a particular signed chamber. Matching the ten triples in Sink's published configuration file identifies L_X with the local incidence key 220088000001000000204080000104. The five L_X cases remaining after the ordinary scans were witnessed by exact rational section multiples and independently matched by a Vieta search. Their integer columns are included alongside the other 41,682 matrices. The field census uses explicit directed determinant checks on every rational case. [Sink, corrected version and submission note](https://arxiv.org/abs/2312.07542v2) · [Sink's L_X construction](https://github.com/eliassink/k3moduli/blob/main/magma/configurations/k3/X)

OpenAI Codex with GPT-6.2 Astra researchers prepared the witness search, exact field decisions and independent signed replay.
