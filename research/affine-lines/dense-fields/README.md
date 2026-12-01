# Field classification for ten projective points with many incidences

For ten distinct spanning points, give each maximal line containing m points weight m−2. Ordinary two-point lines contribute zero. Among all simple projective types of total weight at least 12, **52 admit rational coordinates, 42 are realizable only with irrational coordinates and 29 are nonrealizable**. A projective type here is a rank-three oriented matroid up to relabeling and reorientation.

| Field classification | Projective types | Affine line arrangements obtained by marking a horizon | Planar point order types obtained by choosing a chamber |
|---|---:|---:|---:|
| Rational | 52 | 410 | 1,203 |
| Real, necessarily irrational | 42 | 370 | 1,195 |
| Nonrealizable | 29 | 272 | 867 |
| **Total** | **123** | **1,052** | **3,265** |

With at most four points collinear, a signed deletion census finds 118 projective types. The coordinate calculation realizes 91 of them. Historical signed obstruction certificates exclude the other 27. Exact field calculations separate the 91 realizable types into 50 rational and 41 necessarily irrational. Two implementations verified the signed coordinates, the field obstructions and the symmetry orbits. Filtering the complete [long-flat classification](../long-flat) adds five further projective types. Their chamber counts agree with the independent [signed symmetry census](../ten-point-order-types). [Abstract enumeration](abstract) · [Coordinate solver](solve) · [Independent field audit](audit) · [Integer subtotals](full-reference.json)

One example with ten points forces the parameter t in a projective frame to satisfy **t³−t+1=0**. Its unique real root gives explicit coordinates in a cubic number field. The polynomial has no rational root, so rational coordinates cannot realize this incidence pattern. The signed configuration also has no Perles deletion. The package supplies the coordinates, the defining incidences and all 120 determinant signs. Earlier work classifies many related ten-line arrangements and their defining equations. [Cubic example](solve/cubic-example.json) · [Construction](solve/README.md) · [Amram, Teicher and Ye](https://arxiv.org/abs/1206.2486)

## Consequences for real and rational counts

Among the necessarily irrational types, 23 projective types with no Perles deletion contribute 204 horizon orbits and 668 chamber orbits. Joining them to the complete [Perles extension family](../perles-extensions) exhibits at least **134 necessarily irrational projective types**, with 1,246 horizon orbits and 4,164 chamber orbits. The extra long-flat irrational class in the table has a Perles deletion and is included in that union.

| Family | Real lower bound | Real upper bound | Rational lower bound | Rational upper bound |
|---|---:|---:|---:|---:|
| Nine distinct affine lines | 895,468,748 | 946,108,464 | 895,467,502 | 946,107,218 |
| Ten distinct spanning planar points | 3,721,255,167 | 3,924,160,291 | 3,721,251,003 | 3,924,156,127 |

The earlier real lower constructions already hold within the union of rational projective types and types with a Perles deletion. The 23 additional types are disjoint from that population. Adding their marking or chamber counts therefore strengthens the real lower bounds. The rational upper bounds subtract all 134 known irrational types with the appropriate orbit counts. The rational lower bounds follow by removing the entire Perles contribution from the earlier restricted lower bounds. Rational line coefficients can be scaled to integers. [Field audit of the earlier lower constructions](../perles-extensions/field-bounds) · [Bound arithmetic](field_bounds.py)

## Reproduce the census

Use a writable copy with the sibling research folders present. Python 3.11 or later, SymPy 1.14.0, Node.js and a C# compiler are used. Obtain the normalized nine-point positive and negative parents and symmetric ten-point classes from the [order-type replay](../ten-point-order-types), the incidence-mass table from the [line bounds](../four-triple-lift), and the signed exclusions from the [specialization export](../ten-point-specializations). The screen and abstract enumeration run before the field solver; the signed join and independent audit run afterwards.

    python inputs/screen.py POSITIVE-PARENTS.txt UPDATED-MASSES.tsv
    python inputs/every.py POSITIVE-PARENTS.txt
    python abstract/prepare.py POSITIVE-PARENTS.txt NEGATIVE-PARENTS.txt
    node abstract/census.cjs
    python solve/replay.py
    node abstract/join.cjs NONREAL-WORDS.txt solve/all-real.jsonl
    python abstract/check.py
    python audit/replay.py

Export the [long-flat class list](../long-flat) with its `--classes` option for the unrestricted maximum-line-size total.

    python long_part.py LONG-CLASSES.txt long-selected.jsonl
    node field_totals.cjs long-selected.jsonl solve/summary.json SYMMETRIC.jsonl ../ten-point-order-types/pencil.cjs full-result.json
    python unrestricted/prepare.py POSITIVE-PARENTS.txt NEGATIVE-PARENTS.txt
    python unrestricted/run.py
    node unrestricted/join.cjs abstract/classes.jsonl long-selected.jsonl
    python field_bounds.py

The [unrestricted deletion check](unrestricted) independently obtains all 123 signed projective keys from the nine-point catalogues. The keys match the disjoint union of the 118 small-flat classes and the five long-flat classes exactly.

OpenAI Codex with GPT-6.2 Astra researchers prepared these computations. The FMM projective types and their nine-point realizability classification are due to Fukuda, Miyata and Moriyama. [FMM classification](https://arxiv.org/abs/1204.0645)
