# Independent four-triple census by deleting the affine horizon

For ten simple rank-three projective elements there are 205,721,606 abstract types with a distinguished horizon and four dependent triples. Of these, 1,832,987 have four collinear points. The other 203,888,619 are distributed over 14 linear triple hypergraphs. This is an abstract count; realizability is a separate classification.

## Replay

The input catalogue cache contains positive-parents.txt and negative-parents.txt with the FMM nine-element rank-three signs, and positive-actions.txt and negative-actions.txt with the corresponding signed automorphisms. Use the same prepared catalogue as the abstract-census package. Run Python 3 and a C# compiler with the following command.

    python replay.py --catalogue /path/to/abstract-census-cache --cache ./scratch --csc csc

On Linux add `--csc mcs --runner mono`. The output is restartable by positive parent block. reference.json includes every per-shape abstract marking count, its unmarked reciprocal group mass, and projective class counts for ten shapes. The remaining projective counts are null since no unique-deletion formula applies. Use the primary four-triple census for these unmarked counts.

## Independent accounting

A ten-point signed projective type with label x distinguished determines its nine-point deletion P and a one-element signed extension modulo Aut(P) and reversal of x. The old deletion always has rank three since there are only four dependent triples. Its signed automorphism fixes an extension when the source and transformed suffix agree up to a single overall orientation of the new column. Burnside's lemma gives the number of affine markings for each incidence shape. The program resolves the deleted-horizon orbit only and does not use a ten-element signed canonicalizer.

At each old point, the old rank-two contraction gives the possible directed preexisting rays and intervening sectors for the distinguished new point. The search makes compatible choices across all pivots. A zero new triple contributes one zero at each of its two old endpoints. The branch cutoff is twice the number of remaining zero triples. The independent scalar implementation, TripleCount.cs, uses the number of zeros alone and discards all shape information. On completed runs its total at each parent must equal the sum of all 15 marked counts from the shape-aware implementation.

The shape lookup fixes the first of four triples to {0,1,2} by relabeling, and enumerates every possible choice of the other three. A pair of triples sharing two labels forces four collinear points and all four triples on those points. Otherwise the four edges intersect pairwise in at most one label. Represent each vertex by a bitmask recording membership in the four edges. The multiset of bitmasks, modulo the 24 permutations of the edges, determines the incidence hypergraph up to vertex relabeling. All enumerated patterns match exactly one of the 14 linear shapes or the sole four-collinear shape.

For each shape H and its deletion profile d, let k be the number of its ten vertices whose deletion gives d. The raw extensions over all parents with profile d, weighted by 1/|Aut(P)|, sum to k times the projective reciprocal group mass of H. This is the orbit–stabilizer identity: each projective child T contributes k/|Aut(T)|. Distinct deletion profiles therefore supply independent computations of the same mass for each H. When k=1, the unique vertex is fixed by all automorphisms of T and the number of corresponding marked types equals the number of unmarked projective types. Several shapes have more than one such independent anchor. The weighted and marked columns for every deletion profile are present in reference.json.

Original source signs and classification by Fukuda, Miyata and Moriyama. This independent enumeration and audit were developed by OpenAI Codex with GPT-6.2 Astra researchers.
