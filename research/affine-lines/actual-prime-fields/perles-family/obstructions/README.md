# Three abstract Perles extensions have no realization over any field

The simple rank-three matroid catalogue has **24** ten-element types that extend the nine-point Perles configuration. Exactly **three** are unrepresentable over every field: zero-based MMIB rows **3673, 3679 and 6796**. Each fails because incidence forces an extra collinearity. The other 21 have explicit realizations between the fields of orders 4, 5 and 11. [Original catalogue](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz) · [Sixteen real types](../README.md) · [Five positive-characteristic types](../exceptional/README.md)

## Three short obstructions

In any field realization, the four points 0, 1, 2, 3 lie on the line at infinity. Their directions are (1,0), (0,1), (1,t) and (t,1). The affine points 4 through 8 are (0,0), (1,0), (0,1), (1,t) and (t,1), respectively, with t² = t + 1. In particular t is nonzero. These coordinates follow from the base incidences in every characteristic. Write H for the line at infinity, and ij for the line through points i and j. In the following descriptions a prescribed list consists of **all** old secants that must contain the tenth point. [Derivation of the universal chart](../../free-perles/README.md)

| Catalogue row | Prescribed secants | Why the prescription fails |
|---:|---|---|
| 3673 | 56 and 78 | These distinct affine lines have equations x+y = 1 and x+y = 1+t. Their only projective intersection lies on H. The prescription excludes H. |
| 3679 | 07, 18 and 26 | The first two force the affine point (t,t). Line 26 has equation y = 1+tx, so incidence requires t = 1+t² = t+2. This forces characteristic 2. There t² = t−1 as well, so (t,t) lies on line 35, whose equation is ty = x−1. The prescription excludes 35. |
| 6796 | H and 56 | Their intersection is [1:−1:0], the direction of y = 1−x. It is also the direction of line 78. The prescription excludes 78. |

The following permutations map chart labels 0 through 9 to the original row labels, in order. The replay verifies each full incidence pattern against its row.

| Row | Chart-to-catalogue labels |
|---:|---|
| 3673 | 0, 3, 2, 1, 4, 5, 8, 7, 6, 9 |
| 3679 | 3, 0, 1, 2, 4, 8, 5, 6, 7, 9 |
| 6796 | 0, 2, 3, 4, 6, 5, 7, 8, 9, 1 |

## Why the list is exhaustive

The nine labelled points determine fifteen secants. To add a tenth distinct point to a simple rank-three matroid, choose the old lines on which to place it. Any two chosen lines must be disjoint **on the original nine labels**. Otherwise they would share two elements after extension. Conversely, extend each chosen line by the new point and add a two-point line joining the new point to each uncovered original point. Every pair of elements then lies on a unique line, which defines a simple rank-three matroid with the required deletion. The construction includes a free placement by taking the empty choice.

The counts of disjoint choices using zero, one, two, three or four old lines are respectively 1, 15, 35, 19 and 1. These 71 choices with the base labels fixed give 24 types after arbitrary relabeling of all ten elements. By exact comparison of all 120 triples with the catalogue, their rows are 3671–3680 inclusive, 4412, 4532, 4565, 4596, 4599, 4600, 4724, 4799, 4821, 4939, 4942, 6787, 6796 and 6797.

A separate deletion scan starts with every one of the 10,037 catalogue rows, filters for simplicity, and tests whether removing one label gives the Perles incidence pattern. It finds exactly the same 24. For the 21 positive cases, the checker verifies that each has a positive placement count in at least one of PG(2,4), PG(2,5) and PG(2,11). The hand obstructions rule out the other three even over infinite fields. Adding a loop, adding a parallel copy, or raising the rank by adding a coloop each preserves representability over a field that realizes the base, so none of these extensions adds an obstruction outside the simple rank-three census.

## Replay

Download the original `r03n10.txt.xz` archive. Run `python scan.py /path/to/r03n10.txt.xz` for the standalone deletion scan. Run `python replay.py /path/to/r03n10.txt.xz` from this directory in the research fork for the disjoint-line construction, catalogue bijections and positive-field checks. Both scripts use standard Python 3 and check the archive SHA-256. With another directory layout, use the path overrides in `replay.py --help`. [Independent deletion scan](scan.py) · [Construction and field checks](replay.py)

OpenAI Codex prepared the construction and chart proofs. A separate GPT-6.2 Astra researcher independently scanned the full catalogue. The catalogue is due to [Matsumoto, Moriyama, Imai and Bremner](https://doi.org/10.1007/s00454-011-9388-y).
