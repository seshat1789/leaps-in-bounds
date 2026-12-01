# Re-marking realized projective arrangements of ten points

There are at least **826,986,303** combinatorial types of nine real affine lines, including parallelism and multiple crossings. Re-marking the realized projective witnesses alone gives 826,866,327; a disjoint merge with independently realized long-flat classes raises the lower bound by 119,976. The input geometry sweep produced 655,748,013 distinct marked suffixes before parent symmetry reduction, and the final incidence audit examined 854,337 labelled zero masks and 4,905 unmarked incidence structures.

The exact incidence estimate alone covers 678,544,187 real markings with largest collinear set three and 142,049,210 with largest collinear set four. These are 86.35% and 89.86% of the respective independently enumerated abstract totals 785,839,279 and 158,078,927. The weighted unmarked estimate supplies 82,376,440 nonuniform real projective classes. The global-deficit check gives the same direct lower.

Every realized projective configuration of ten points supplies a real affine line arrangement for each inequivalent choice of the line at infinity in its dual. A construction starting from a nine-point projective parent initially recognizes just the newly added tenth point in this role. Changing the horizon within the same realized type improves the lower bound. This directory combines the four-realization secant census with exact orbit accounting. It enumerates degeneracies as well as configurations in general position.

## Orbit counting

Fix a connected nine-point parent P and its oriented labelled chirotope. Write G(P) for the group of label permutations preserving it up to reorientation. The observed one-point suffix has 36 pair signs, taken modulo simultaneous reversal of the new column. For a fixed marked child (T,x), its possible labelled suffixes under this fixed parent form an orbit of size |G(P)|/|G(T,x)|. A parent permutation lifts to a reorientation uniquely up to simultaneous sign on the connected parent, and reversal of the new element has already been factored out. Thus any subset of v recognized suffixes for that marking contributes at most 1/|G(T,x)| to the sum v/|G(P)|. Deleting the marked point recovers its parent, so distinct parent types are disjoint at this stage.

Let H be any invariant of the projective configuration and let c denote an invariant color of the marked point. Within a fixed H suppose m_c is the number of vertices of color c, determined by H. Sum the observed raw suffix counts divided by parent order in this bucket to obtain W_c. Over all represented unmarked realized projective types T of H, put M=sum 1/|G(T)|. Orbit-stabilizer gives sum 1/|G(T,x)|=m_c/|G(T)| when summed over all marking orbits of color c of any one T. Hence W_c≤m_c M. For every color d, the number of real marking orbits is at least ceil(m_d max_c(W_c/m_c)). Separately, summing ceil(observed/|G(P)|) over each parent gives the ordinary marked lower in each disjoint H,d bucket. The calculation takes maxima only within matching disjoint categories or between complete estimates of the same stratum.

The first coloring uses the numbers of incident collinear triples. The main refinement regards the 120 possible zero triples as a ten-vertex hypergraph. Pair the canonical unmarked incidence structure H with its exact vertex orbit c in that hypergraph; its multiplicity is the number of vertices in that orbit. The oriented projective group is a subgroup of this incidence automorphism group. A separate two-round refinement, using the incident triples and the current colors of their other vertices, provides a comparison. The incidence argument only certifies a lower bound for real oriented types: realizability comes from the explicit input coordinates.

## Exact geometry and canonicalization

The native sweep joins all pairs of nine realized homogeneous points. Along each join it sorts every crossing by exact rational comparison, groups equal events, and visits each remaining open edge, face, and nonold vertex. It unions normalized signed suffixes across four different realizations of the same labelled parent. Distinct signed words can have the same zero mask. The geometry stage keeps their multiplicities under the original 84-entry parent zero pattern and the 36-bit suffix zero mask. There are 4,025 labelled parent patterns in this input. The ordered old pairs and triples both use colex order.

For every combined hypergraph the exact canonicalizer repeatedly partitions the vertices using their incident neighbor-color pairs. It individualizes vertices of a nontrivial unresolved cell and explores the resulting branches; verified transpositions that preserve the entire edge set remove redundant branches. When all remaining ties consist of interchangeable vertices, every within-cell order gives the same labeled edge set. Take the smallest complete 120-bit edge vector among the leaves. Isomorphic inputs give the same code, and equal codes supply a labelled isomorphism. The correspondences between minimizing orders and the checked twin transpositions give all vertex orbits. Orbit bitmasks use positions in a minimizing order. Markings within the same incidence orbit may still differ as oriented types; that can only raise the true count.

The coordinate sweep covers all rational parents except the nine-point near-pencil. The Perles parent is included separately over Q(sqrt(5)); its 15 secants yield 66 faces, 107 edges and 33 nonold vertices. Whenever a generic realization from the prior census has more faces than the four-model union, its face total can be substituted in that parent and same zero-mask bucket. The number of faces of the projective secant arrangement is (s-8)/2-v for s admissible strata and v nonold vertices, by projective Euler and removal of the nine old vertices.

The simple rank-three disconnected nine-point parent is a near-pencil. It is omitted from the group-weighted sweep. A ten-point near-pencil has only near-pencil or rank-two nine-point deletions and therefore occurs nowhere in that sweep. Its two marking orbits (on or off the long line) are added explicitly. The rank-two all-parallel arrangement adds another one. The known general-position count 3,111,341 replaces the uniform incidence bucket.

## Replay

Python 3.10 or later and a C# compiler with System.Numerics are required. The optional independent oriented audit uses Node.js. The Python replay uses the standard library. The FMM source classification is described in the original paper; its public catalogue provides the realizable nine-element projective parent signs. [Fukuda, Miyata and Moriyama](https://doi.org/10.1007/s00454-012-9470-0) · [Archived catalogue](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip)

Use the cache from the [four-model realization replay](../real-lower/README.md). The driver pins all seven input hashes. It accepts both LF and CRLF when a purely textual transfer converted line endings.

| Input | Meaning |
|---|---|
| paired.txt and extra.txt | Two independently constructed rational models and two additional exact perturbations for each rational parent |
| positive.txt | 460,779 FMM nine-point chirotopes in source row order |
| positive-orders.u16 | One little-endian uint16 parent permutation group order per row |
| four-realizations.txt | 45-bin per-parent four-model membership histogram |
| generic.u16 and vertices.u16 | Generic realization stratum sizes and nonold vertex counts, in the same catalogue order |

Run the following command, setting --csc to the path of a compatible compiler. On Linux with Mono use --csc mcs --runner mono.

    python replay.py --paired INPUT/paired.txt --extras INPUT/extra.txt --parents INPUT/positive.txt --orders INPUT/positive-orders.u16 --membership INPUT/four-realizations.txt --inputs INPUT --cache CACHE --csc csc

Reusing CACHE after an interruption resumes the native sweep at complete 2,048-parent checkpoints. It contains the normalized input templates, sparse binary weights, an immutable-final-file manifest, the exact incidence cache and result.json. The file manifest/manifest.json lists raw sparse files relative to CACHE and additive weights relative to the manifest. Each binary sparse row consists of a little-endian uint64 key (template index above the low 36 zero-mask bits) and a positive int64 numerator in units of 1/144. The denominator is a common multiple of the parent groups. An independent population check compares every native block to the pinned membership census and independently totals the weights from the group orders.

    python audit.py --paired INPUT/paired.txt --extras INPUT/extra.txt --parents INPUT/positive.txt --orders INPUT/positive-orders.u16 --cache CACHE

The audit regenerates every one of the 15,299 four-model suffixes on ten distributed parents using primitive integer cross products, rather than the native line sweep. It compares all 197 observed degree/color buckets and both kinds of weighted total. The independent oriented canonicalizer finds 13,092 projective types and 130,732 marking orbits on this complete pilot. On a separate 172-type control, an independent all-roots incidence procedure confirmed 17,200 within-type equivalence decisions.

The optional disjoint comparison in the output combines the independently witnessed largest-flat 5–9 counts with the present incidence estimate for largest flats 3 and 4, the known uniform count (largest flat 2), and the all-parallel case (rank two). Near-pencils are already included in the independent largest-flat 9 count. The separate global-deficit comparison uses the upper bound 197,508 on all remaining real nonuniform projective marking deficits; it is reported independently of the direct weighted lower.

OpenAI GPT-6.2 Astra produced this re-marking argument and implementation. The secant sweep and oriented canonicalization controls reuse earlier independent Astra implementations for the same project.

For a second full arithmetic audit, run `python mass_audit.py CACHE`. It validates each frozen weight file against its SHA-256, reconstructs the totals by unmarked incidence class and exact orbit, verifies the orbit masks partition all ten positions, and recomputes every largest-flat subtotal directly as a maximum of integer ceiling ratios.

The long-flat contribution is supplied in 1,144 joint buckets of the ordinary degree histogram and the marked vertex degree. Regenerate it from the [complete long-flat classification](../long-flat/README.md) using the class export option. This option streams the same lossless canonical keys that the classifier hashes in its published receipt. From this directory run the following commands, providing the source archive arguments to the first command when using existing downloads.

    python ../long-flat/replay.py --cache long-cache --classes long-cache/classes.txt
    python import_classes.py long-cache/classes.txt long-cache
    node long-buckets.cjs long-cache/classes.jsonl long-cache/forbidden.jsonl rebuilt-long-buckets.txt

The expected SHA-256 of rebuilt-long-buckets.txt is b7d65daec68b8c03c9cffdd976ec7463d50a2d488b9ab0c8f4810454c2839f15. The calculation omits the 207 verified forbidden classes and retains 328,594 real projective classes. Each projective class with ten oriented marking orbits contributes its ten labels directly. For symmetric classes the signed canonicalizer recovers one representative per marking orbit. The resulting 3,280,299 marks divide into 3,243,724 with five collinear points, 36,206 with six, 356 with seven, 11 with eight and two with nine. Rank two is separate. To combine with the short-flat census, sum the structurally certified real counts of maximum flat three or four by ordinary degree histogram and marked degree. In each such bucket take the maximum of the original all-flat estimate and the known exact long-flat count plus the witnessed short-flat count. Uniform configurations and the all-parallel arrangement are then added.
