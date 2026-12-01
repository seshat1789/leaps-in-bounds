# Ten projective points with three collinear triples forming a triangle

The incidence hypergraph has three edges of size three. Each pair meets at one vertex, and the three intersection vertices are distinct. Each edge has one additional private point. The other four points are isolated in this hypergraph.

## Reproduce the census

Use Python 3.11+, NumPy, Node 18+ and a C# compiler with System.Numerics. Supply the original Fukuda–Miyata–Moriyama archives r_n9r3.zip and n_n9r6.zip and the 242 uniform certificates from reuellee/finite-certificates (commit 8829eb38cd33b4e9355b09667efcbad5afedc83d). The replay validates these inputs against their exact SHA-256 digests. It needs no network and runs on one core. The signed minimum keys, integer coordinates and local checkpoints are regenerated in the cache.

    python replay.py --positive r_n9r3.zip --negative n_n9r6.zip --seeds certs_3_10_nonrealizable.jsonl --cache ./triangle-cache --csc csc

On Linux, use `--csc mcs --runner mono`. Option `--prepare-only` rebuilds the parent list and forbidden proofs.

## Abstract coverage and signed isomorphisms

Delete any one of the three private points. The resulting nine-point parent has exactly two intersecting collinear triples. There are 54,228 realizable and eleven nonrealizable parent types in the FMM sources. Conversely the new point must lie on exactly one ordinary old secant joining a private vertex of the first surviving line to one of the second. There are four such old pairs. All other new brackets must be nonzero. The contraction enumeration exhausts the allowed pairs of signed sectors or boundary rays around each old point, imposes pairwise bracket-sign equality with the alternating convention and identifies the two opposite orientations of the new column.

For each of three private anchors, take its own triangle side as the horizon. Its two other points are ordered in both possible ways. In the contraction at the anchor the seven finite directions are distinct. Reorient them into a common semicircle using a point of the horizon as cut and sort by bracket comparisons. Traverse this sequence either way. These twelve label orders are invariant under signed relabeling as a set. Use the three corners and the first isolated point of the sequence as a projective frame. The four frame gauges make all four sorted frame minors positive. Normalize the remaining columns by their first nonzero minor with a pair of frame points. Keep the least packed ternary signed-word among the twelve orders. Equal minimum orders are in bijection with signed label automorphisms, with the connected chirotope's scalar normalization fixed. The action on labels gives the marking orbit count. Distinct signed canonical words count distinct projective types. Each byte packs five signed minors as base-three digits (negative, zero, positive). Each 25-byte record adds a final byte 16 times the marking count plus the group order.

## Nonrealizable classes

A type having a nonrealizable nine-point deletion cannot be realized. The negative-archive branch generates all such triangle children. The second branch verifies the exact signed bracket inequalities for the 242 uniform certificates, finds individually collapsible triples, and chooses triples forming the required incidence shape. Distinct edges meet once. The combined specialization preserves the three-term chirotope axiom by the compatible-flat argument in the specialization census. If this triangle specialization were realized, moving each side's private point slightly across its own side in the direction required by the original uniform bracket would restore that uniform type. No other prescribed zero involves this private point. By continuity, a sufficiently small perturbation preserves every previously nonzero bracket. This gives a contradiction for each such child. Both sets are deduplicated and every excluded key must also occur in the full abstract census.

## Integer witnesses

Choose one triangle side at infinity. Its corners give the horizontal and vertical directions. Its private point is the third direction. For the seven finite points, one pair ties in the horizontal ordering and another pair ties in the vertical ordering. The two pairs share the projected third corner, and all third-direction projections and all finite triple orientations are strict. Sample integer horizontal gaps and solve for positive vertical gaps and the third direction using a phase-I simplex. Equal ranks share identical coordinates on the tied axis. Lift the result to integers and test every one of the 120 signed minors. Six choices of frame and an increasing deterministic gap search give retry paths. The downstream Python audit decodes the integer witnesses and recomputes every signed determinant with unbounded arithmetic to recover the full ternary key. A failed trial certifies no exclusion.

Original code and counts by OpenAI Codex with GPT-6.2 Astra. Primary source data by Fukuda, Miyata and Moriyama, and the finite-certificates project.

| Census | Projective types | Affine marking orbits |
|---|---:|---:|
| Abstract | 3,070,402 | 30,700,392 |
| Excluded by exact nonrealizability proofs | 6,891 | 68,834 |
| Integer-realizable | 3,063,511 | 30,631,558 |

Among the integer-realizable types, 3,062,679 have trivial label group, 720 have group order two and 112 have order three. The reciprocal symmetry mass is 9,189,229/3. An independent native contraction enumeration counted 9,238,118 signed children over the 54,239 parent types. Its weighted sum divided by three is 9,209,876/3, the same as the full abstract class histogram. The divisor three counts the three distinguished private vertices that can be deleted. A separate general-frame canonicalizer checked every one of the 846 nontrivially symmetric abstract classes and 3,008 sampled asymmetric classes for both label-orbit count and stabilizer order.

Primary sources are the [Fukuda–Miyata–Moriyama classification](https://arxiv.org/abs/1204.0645), the [archived positive signs](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip), the [archived dual negative signs](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip), and the [pinned uniform obstruction certificates](https://raw.githubusercontent.com/reuellee/finite-certificates/8829eb38cd33b4e9355b09667efcbad5afedc83d/ai/omreal/certs_3_10_nonrealizable.jsonl).
