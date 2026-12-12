# A certificate for 17 disks in an equilateral triangle

The proposed exact side for 17 unit disks is **6 + 4√3**. The matching construction appears in [Melissen and Schuur (1995), Figure 2](https://ris.utwente.nl/ws/portalfiles/portal/6509759/Melissen95packing.pdf#page=5). [Read the computer-assisted lower bound](PROOF.md). It covers arbitrary real centers, including an arrangement in which one disk is free to move. The result is offered for review.

## Replay

Download this directory, open it in a terminal and use Python 3.10 or later. No additional libraries, optimizer, network connection or precomputed cache are required.

~~~sh
python verify.py
python independent.py cover.json.gz
python local_audit.py
python faults.py
~~~

The first command verifies the global exclusion trees and the local linear inequalities. The next two repeat those checks with separate implementations. The final command runs 16 negative controls. The mathematical steps connecting these finite checks are in [PROOF.md](PROOF.md).

| Check | Expected output |
| --- | --- |
| Global trees | 279 records, 155,679 trims, 6 forks, 282 pair terminals |
| Local terminals | One each of 1, 6 and 12 |
| Coverage | 1,623 images, 81,604 partial omission sets in the first check, all 319,770 occupancies in the second |
| Local bounds | 78, 84 and 84 directions. Largest numerators 946460070, 946450270 and 846510656, all below one billion |
| Damaged examples | 16 rejected |

[receipt.json](receipt.json) gives digests, counts and replay measurements. Both checkers use integer arithmetic throughout. They share the mathematical argument. Separate AI verification tasks developed the independent checkers, so external review remains valuable.

## Data

**cover.json.gz** decompresses to a list of pairs. Each pair contains a 25-bit mask of required occupied cells, with the low bit denoting cell 0, and a preorder list of unsigned 32-bit instructions. All records include the three fixed corners. The top five bits give the tag. Offsets in this table count from the low bit, starting at zero.

| Tag | Encoding | Meaning |
| --- | --- | --- |
| 0 through 24 | j in bits 22–26, k in 19–21, t in 0–18 | Retain a bound on cell i given by the tag. For k = 0, 1, 2 retain coordinate k at least t. For k = 3, 4, 5 retain coordinate k−3 at most t. Use cell j to exclude the other side. |
| 25 | i in 5–9, j in 0–4 | These two cells cannot both be occupied within the current bounds. |
| 26 | i in 21–25, k in 19–20, t in 0–18 | Split coordinate k of cell i at t. The subtree for coordinate at least t comes first. |
| 27 | Reference index in 0–26 | Every site of the indicated rigid core is in its prescribed neighborhood. |

Unused bits must be zero. The reference index is six times the figure number (A = 0, B = 1, C = 2) plus the zero-based lexicographic index of a coordinate permutation. The two checkers recover the same 18 labeled reference maps, once directly from triples and once from Cartesian sites.

**weights.json** contains one array for each of A, B and C in original orientation. For each noncorner site in increasing cell order, test the negative then the positive of each coordinate in order. Each test has one nonnegative multiplier per contact in lexicographic pair order followed by one per active noncorner wall in site and coordinate order. The third displacement coordinate equals the negative sum of the first two. No dual solution or tolerance from a linear programming package has to be trusted.

## Discovery

The search used a triangular grid, maintained coordinate bounds for each cell and tightened a bound whenever the cut-off polygon was incompatible with a neighbor. It split a wide interval when no bound moved. Removing unnecessary occupied labels from successful trees made the same exclusions usable for many full placements. A second pass removed individual cuts whose deletion still permitted the rest of the tree to replay. Linear programming suggested local multipliers, which were scaled and rounded to integers. The checkers require only the retained data.

OpenAI Codex derived and implemented the lower-bound argument, including separate checks of the geometry, global arithmetic and local linear systems. The construction is credited above. No priority or uniqueness claim is made.
