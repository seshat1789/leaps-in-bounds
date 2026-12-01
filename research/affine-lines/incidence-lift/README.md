# Real affine line arrangements from ten-point incidence mass

This calculation gives lower bounds on the numbers of affine combinatorial types of 10, 11 and 12 real lines. It starts with a table of realizable ten-point projective incidence classes, constructs guaranteed eleven-point extensions, and counts inequivalent choices of the horizon. Points and lines are dual throughout. The rank-two all-parallel type is counted separately.

| Number of affine lines | Realizable types, at least | Construction giving the bound |
|---:|---:|---|
| 10 | 223,492,580,072 | Mark any label of an eleven-point projective class |
| 11 | 74,375,713,018,912 | Add an isolated label, then mark any label |
| 12 | 29,262,529,274,216,801 | Add two isolated labels in succession, then mark any label |

The 4,905 ten-point incidence classes yield 109,808 eleven-point invariant buckets. The certified sum of their lower projective masses is 750,934,860,720,613 / 36,960. The alternatives evaluated for each line count are recorded in `reference.json`.

## Reproduce the result

Python 3.10 or later suffices. All scripts use only the standard library. The table contains one row per observed ten-point incidence class: a hexadecimal 120-bit zero-triple mask, followed by the numerator and denominator of a lower bound for its mass. Bits follow the ordinary lexicographic order of triples of labels 0 through 9. These are aggregate evidence derived from the realization census; no archived matrices are included.

```sh
python lift.py ten-point-masses.tsv --expected reference.json
python check_geometry.py ten-point-masses.tsv
```

The first command reproduces the numerical bounds. The second independently computes every old-class geometry charge by exhaustive enumeration of fixed-line matchings. To rebuild the table, run the companion ten-point re-marking census from its original inputs. Supply its immutable manifest, with the referenced mask files and templates in their documented relative locations.

```sh
python build_mass.py /path/to/cache/manifest/manifest.json rebuilt.tsv
python lift.py rebuilt.tsv --expected reference.json
```

The complete manifest covers all 460,777 rational non-near-pencil parents. The calculation combines 854,337 labelled incidence patterns into 4,905 exact incidence hypergraphs. The table builder checks every manifest component and recomputes the incidence hypergraph canonical forms. The file `table-receipt.json` records the final input and table hashes. The manifest also authenticates the additional weight file covering the Perles and face contributions.

## Interpreting the input mass

For an incidence hypergraph H, the mass is the sum of 1/|Aut(T)| over its observed **oriented projective types** T. Here Aut(T) is the group of label permutations preserving the chirotope up to reorientation. The hypergraph H stores all old collinear triples, so distinct oriented types may have the same H. The census includes connected simple rank-three parents. A disconnected ten-point near-pencil cannot have a connected nine-point deletion.

A marking in an orbit of k labels of T contributes k/|Aut(T)| to the marked mass by orbit–stabilizer. For each orbit c of the incidence hypergraph, with k labels, the re-marking census supplies a lower bound W(H,c) on the marked mass attained with the mark in c. Thus max_c W(H,c)/k is a lower bound on the unmarked mass of H. The sparse input stores W in units of 1/144. The argument also works with any relabeling-invariant vertex colors, which may be coarser than the full incidence orbits.

For the uniform sectors we use the exact chamber-stabilizer masses for ten and eleven old labels. With m labels there are 1+choose(m,2) projective chambers, so the total projective mass is the sum of reciprocal chamber stabilizer orders divided by this number. For m=10 there are 14,309,547 real point order types. The nontrivial chamber groups have the following counts (all other types have trivial group).

| Group | D1 | D2 | D3 | D5 | D9 | D10 | C2 | C3 | C5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Count | 13,021 | 27 | 10 | 4 | 1 | 1 | 234 | 84 | 3 |

Here Dk has order 2k and Ck order k. Subtract the sum of count times (1−1/group order) from 14,309,547, then divide by 46. This gives mass 13,991,896/45. The eleven-point mass, obtained from the same chamber count with divisor 56, is 458,557,589/11. [Rote, §8.3, Table 6](https://arxiv.org/pdf/2503.02336#page=18) · [Aichholzer–Krasser, Table 1](https://doi.org/10.1016/j.comgeo.2005.07.005)

## A generic realization with controlled secants

In any realization, hold every line containing at least three old points fixed and pin each old point lying on at least two such lines. A point on exactly one such line may move along it; any other unpinned point may move in a small open neighborhood. Preserve all original nonzero determinant signs by taking sufficiently small neighborhoods. All original zero determinants persist on their prescribed lines.

An ordinary secant through two pinned endpoints is fixed too. Generically, an external concurrence of at least three secants can involve only fixed secants. Indeed their old-label supports are disjoint. Pick a movable endpoint u of an ordinary participating secant uv and fix the other old points. The meeting point q of the other two secants differs from v. Requiring u to lie on qv selects a proper subset of its allowed neighborhood. If u must stay on a prescribed multiple line, v lies outside that line because uv is ordinary. There are finitely many candidate concurrences, so one perturbation avoids them all at once.

For m old points let L be the number of distinct secants, d_i the number through point i, and Q the sum of the d_i. The number of external secant pairs is choose(L,2) minus the sum of choose(d_i,2). Each external pair containing a movable secant is now an ordinary vertex. For a disjoint pair of fixed secants a,b, an external k-fold vertex through them satisfies k≤K, where K equals two plus the maximum number of pairwise disjoint fixed-line supports disjoint from a and b. Every such vertex uses disjoint old-label sets.

The following charges for one disjoint pair give valid lower bounds, taking K=2 for an ordinary pair.

| Quantity | Charge |
|---|---:|
| External vertices | 1/choose(K,2) |
| Secant–external-vertex incidences | 2/(K−1) |
| External contribution to faces | 2/K |
| External vertices on the specified secant a | 1/(K−1) |

At an actual k-fold vertex there are choose(k,2) pairs and k secants. With K=k the charges sum to 1, k and k−1 respectively. On a specified secant there are k−1 pairs and the last charge sums to 1. Increasing K only reduces a charge. Round up the summed external vertex charge for the lower bound v; add Q to the rounded incidence charge for the edge lower bound e; add 1+Q−m to the rounded face contribution for f. These formulas follow from the cyclic sequence of vertices on each projective line and Euler's formula for the projective plane. The code uses integer arithmetic scaled by 420.

## Creating and re-marking the eleven-point children

For each source incidence class and each of its represented oriented types, use the generic realization above. Each open face gives a child whose new point is isolated in the zero-triple hypergraph. On a secant a, its number of open edges equals its number of vertices. Add the old points of a to the lower bound on its external vertices from the last charge. Each such interval produces a child whose new point lies only on a. Every guaranteed ordinary external vertex gives one child whose new point lies on exactly the two secants through it. Uncertain fixed vertices are omitted. Each included placement has a distinct determinant sign word up to reversal and produces an explicitly determined extended incidence pattern.

Multiply each such count by the lower source mass. Sum over sources into buckets indexed by an eleven-point invariant and the color of the new mark. The invariant consists of the sorted multiset of refined vertex colors, f, e, v, L, Q and the number h of isolated old labels. Colors encode the multiple-line sizes at a point and the analogous colors of neighbors on each incident multiple line. The aggregate for a color cannot exceed its multiplicity times the true unmarked mass of the bucket. As before, take the maximum bound over colors. Equivalent label permutations cannot exchange different buckets. A computational shortcut permutes old points with identical sets of incident multiple lines. It changes no incidence pattern up to relabeling.

For affine 10-line types, all eleven labels of a nonuniform projective child may now be marked. For each color of cardinality k the number of inequivalent markings is at least the ceiling of k times the lower mass, and at least the ceiling of the directly witnessed marked mass of that color. Sum over disjoint colors and buckets.

## More lines and one more isolated label

For a projective parent with f faces, e edges, and v nonoriginal vertices, r ordered new labels may choose distinct vertices and arbitrarily repeated faces or edges. Distinct points are available in every positive-dimensional stratum. With s=f+e+v the counts for r=1,2,3 are respectively s, s²−v and s³−3sv+2v; equivalently they are the derivatives at zero of exp((f+e)t)(1+t)^v. Multiplication by the lower parent mass accounts for parent symmetries. Each tuple is distinguishable by retaining the old parent and each individual new label. The final new label is the horizon. Forgetting the other auxiliary labels of an affine n-line child costs at most (n)_(r−1) ordered choices from its n unmarked labels, where the subscript denotes a falling factorial. For uniform parents discard all-face tuples, ensuring disjointness from the separately added general-position sector.

Alternatively, adjoin an isolated label on one of the f open faces. The daughter mass is at least f times the source mass divided by h+1. Deleting any isolated label of the daughter recovers the same source incidence hypergraph up to relabeling, so daughters of different source invariant buckets are disjoint. One may perturb each daughter realization generically before continuing. For m old points, adjoining the isolate introduces m moving secants and 2m old incidences. The number of additional external pairs is Δ=mL−Q. The old fixed secants and their matching caps do not change. The new lower bounds are f+2m−1+Δ, e+2m+2Δ, and v+Δ with L+m secants and Q+2m incidences. Repeat this construction or mark all daughter labels. The program compares the resulting **whole-family** lower bounds and keeps the strongest at each n; overlapping alternative constructions are never added.

Add the independently known or bounded general-position counts 458,563,912, 45,438,888,365 and 6,081,237,892,789 for n=10,11,12 and one all-parallel rank-two arrangement. The new bounds concern real affine types with the arrangement's combinatorial equivalence, rather than a count of realization-space components.

OpenAI Codex with GPT-6.2 Astra researchers developed these incidence bounds and wrote the replay. The nine-element source classification is due to Fukuda, Miyata and Moriyama. [FMM classification](https://arxiv.org/abs/1204.0645)
