# The three Station records produce four isometry classes under mixing

In the published common coordinate frame, the three 604-point constructions in dimension eleven and their antipodes give 840 distinct rows. Their largest compatible subset has **604** points. There are exactly **eight** labelled maximizers in **four** isometry classes. The same results hold after adjoining all 582 points of the separate classical configuration stored in the archive, which enlarges the pool to 1,332 distinct rows.

A fourth class is obtained by taking the 496 core rows of Construction 3 followed by the 108 extension rows of Construction 1. Its contact count distinguishes it from all three records in Station's table.

| Representative | Contact pairs | Antipodal pairs | Distinct off-diagonal inner products |
|---|---:|---:|---:|
| Station Construction 1 | 19,704 | 302 | 22 |
| Station Construction 2 | 22,904 | 302 | 14 |
| Station Construction 3 | 22,840 | 238 | 15 |
| Construction 3 core with Construction 1 extension | 19,640 | 238 | 23 |

Using the zero-based NumPy conventions of the source, the mixed witness is config_coefficients[2,:496] followed by config_coefficients[0,496:]. Its 182,106 pair tests and its norms are verified exactly. Station's §2.1 gives the three source configurations, §4 treats the classical norm-four shell, and Theorem 5.4 classifies the four 496-row selections of the 624-row integer parent. The present finite calculation allows all the extension rows and the supplied classical configuration simultaneously. Separate searches for the mixed contact count did not locate an explicit published identification of that fourth class. The isometry distinction is relative to the three listed source records. [Station paper and checked construction data](https://dualverse.ai/station/math/kissing-number-dimension-11/)

## Replay

From this directory run

    python replay.py

The only external input is the published station.npz, SHA-256 61b3a572ad194a3b97d8bcae8694d57ae676328a81ef0e4db95e57a2c9d44f37. The script locates it in ../ by default; alternatively pass its path as the first argument. Place cliques-1332.json beside the script. Only the Python standard library is required. The exact replay output is receipt.json.

## Why the maximum is 604

The native coordinate encoding is (p+q√2)/6. Every row has squared norm 4 and compatible rows have inner product at most 2. Thus two distinct rows conflict exactly when their integer numerator satisfies A+B√2>72. The verifier compares this sign with integer arithmetic. Antipodal completion enlarges the three records' 776 distinct rows to 840, including the 624-row parent. The explicit 582-row classical configuration contributes 492 further rows in its stored frame.

The 840-row conflict graph has 368 isolated rows and three nontrivial components. The components have 128, 128, and 216 vertices and 384, 384, and 642 edges respectively. The verifier uses Construction 1 to bipartition each component and finds a perfect matching. A compatible set contains at most one endpoint from each matched pair. This bounds its size by 368+64+64+108=604.

For equality, orient each matching edge from its Construction 1 endpoint aᵢ to its opposite endpoint bᵢ. A maximum must choose exactly one endpoint. If aᵢ conflicts with bⱼ, choosing aᵢ forces aⱼ. The verifier checks that the resulting implication graph on the matched pairs in each component is strongly connected. Consequently there are exactly two choices per component, its entire left side or its entire right side. The three independent choices give all eight labelled maxima.

In the 1,332-row pool, cliques-1332.json partitions all rows into 65 singletons, 350 conflict pairs and 189 conflict triples. A compatible set takes at most one from each, giving the same 604 bound. A maximum must choose one from every clique. If a candidate conflicts with every remaining choice of a different clique, it can be removed. This propagation eliminates 475 of the 492 extra candidates. Forcing each of the 17 survivors, in turn, empties a clique. Thus every maximizer lies in the original 840-row pool.

Across the eight maxima, global negation identifies each of the two pairs with 238 antipodes. The zero-based coordinate permutation (0,1,7,3,9,10,6,2,8,4,5), listing the destination of each source coordinate, identifies the two labelled centrally symmetric choices with the same extension. The four different contact counts prove the converse distinction. All four equivalences are verified on the explicit row sets.

OpenAI Codex derived the finite mixing certificate and the mixed configuration from Station's published data.
