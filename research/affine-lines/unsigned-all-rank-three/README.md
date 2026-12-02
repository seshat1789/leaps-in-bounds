# Rank-three matroids with loops and parallel elements

Among all 10,037 unlabelled rank-three matroids on ten elements, 9,567 have a rational representation, 9,616 have a real representation, 9,725 have a complex representation, and 9,867 have a representation over some field. The latter count includes all representable characteristics. The remaining 170 have no representation over any field.

| Field or class | Simple types | Nonsimple types | All types | Labelled simple | Labelled nonsimple | All labelled |
|---|---:|---:|---:|---:|---:|---:|
| All matroids | 5,249 | 4,788 | 10,037 | 13,480,967,629 | 3,388,436,546 | 16,869,404,175 |
| Rational | 4,897 | 4,670 | 9,567 | 12,880,460,389 | 3,340,573,346 | 16,221,033,735 |
| Real | 4,942 | 4,674 | 9,616 | 13,009,010,629 | 3,345,562,946 | 16,354,573,575 |
| Complex | 5,019 | 4,706 | 9,725 | 13,136,644,429 | 3,360,300,746 | 16,496,945,175 |
| Some field | 5,094 | 4,773 | 9,867 | 13,220,576,029 | 3,378,734,546 | 16,599,310,575 |
| Characteristic 2 | 4,442 | 4,460 | 8,902 | 11,665,374,829 | 3,126,898,346 | 14,792,273,175 |
| Characteristic 3 | 4,937 | 4,687 | 9,624 | 12,924,897,229 | 3,337,015,946 | 16,261,913,175 |
| Characteristic 5 | 5,003 | 4,706 | 9,709 | 13,079,793,229 | 3,360,300,746 | 16,440,093,975 |
| Any fixed prime characteristic ≥7 | 5,019 | 4,706 | 9,725 | 13,136,644,429 | 3,360,300,746 | 16,496,945,175 |

The positive-characteristic columns use algebraic closures. A representation may require an extension of the prime field. The JSON table gives the same breakdown for every size from three through ten; fewer than three elements cannot have rank three.

## Replay

Use Python 3.10 or later with the standard library. Place the original files r03n03.txt through r03n09.txt and r03n10.txt.xz from the MMIB database in INPUT. FIELDS is the characteristic-zero catalogue TSV; PRIMES is the positive-characteristic catalogue TSV. The two tables use original ten-element MMIB row indices. The replay verifies their pinned digests.

    python replay.py INPUT FIELDS PRIMES OUT

OUT/ten-rows.tsv assigns a field classification and automorphism order to every original ten-element row. It records the number of loops, the parallel block sizes in order of least original label, the simplification size and its literal zero-based row in the corresponding original MMIB catalogue. The generic_ten_index is the original ten-element simple row obtained by freely adding points to the simplification. It allows a direct lookup in both source field tables. The output must match the shipped compressed catalogue and all published counts. [MMIB original data](https://github.com/gmou3/matroid-database) · [Enumeration paper](https://doi.org/10.1007/s00454-011-9388-y)

## Simplification and labellings

An element absent from every basis is a loop. Among the remaining points two are parallel precisely when no basis contains both. The algorithm partitions nonloops by parallelism and checks every supplied basis or nonbasis against the simplified rank-three word. Restricting a representation to one element per parallel class preserves rank. Conversely each parallel element can repeat its representative column and every loop can be represented by zero.

The field tables concern ten-element simple configurations. A smaller simple type is looked up after padding it with generic new points whose triples with previous distinct points are all bases. Over an infinite field a finite union of proper point and line exclusions cannot exhaust the plane. Thus generic extension and restriction preserve representability for Q, R, C and each algebraic closure, and for existence over some field by allowing field extension first. Within a fixed simplification size, adding isolated vertices to the dependent-triple hypergraph also preserves and reflects isomorphism: a relabelling can exchange isolated vertices without affecting any dependent triple. Exact incidence-preserving isomorphisms identify all MMIB rows.

Let M have l loops and nonloop blocks of sizes b_i. The automorphism group order is l! times the product of b_i!, times the order of the automorphism group of the simplification preserving those sizes. Directly counting label permutations preserving the full set of basis triples checks that product on every original ten-element row. For each permutation count, the search refines incidence colours, enumerates candidate images compatible with earlier triple tests, and counts interchangeable unused target labels with multiplicity. Interchangeability requires that swapping those labels preserve every triple and its initial colour. An isomorphism class on n labels then has n!/|Aut(M)| labellings.

All smaller n-element classes can be recovered uniquely as ten-element rows with at least 10−n loops, after removing 10−n loops. The row counts obtained this way agree field by field with direct classification of every original MMIB catalogue at sizes three through nine. A second labelled count uses S(n+1,m+1) times the number of labelled simple m-element matroids, summed over m, with S a Stirling number of the second kind. Partition the n labels plus one dummy into m+1 nonempty blocks. Labels sharing the dummy block are the loops; the remaining blocks are the parallel classes. Ordering the nonloop blocks by least label canonically transfers each labelled simple m-matroid. The transform agrees with the direct automorphism count for every size and field. Adding the single rank-two linear space to the simple rank-three total also matches OEIS A056642 through n=10. [OEIS A056642](https://oeis.org/A056642)

Research replay prepared with OpenAI Codex (GPT-6.2 Astra). Field classifications are inputs provided by the companion simple-matroid certificates.

