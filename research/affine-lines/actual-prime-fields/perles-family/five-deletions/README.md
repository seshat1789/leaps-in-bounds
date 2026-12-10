# The five-deletion Perles extension and its projective symmetry group

Zero-based catalogue row 6797 has one unlabelled projective realization class over every field K admitting the Perles base. Its group of projectivities preserving the ten-point set is **dihedral of order 10** outside characteristic 5. In characteristic 5 it is the full **affine group of the line over F₅, of order 20**. With the ten labels fixed there are respectively two classes and one class under PGL(3,K).

The unique five-point line is the horizon. Each of its five points can be deleted to recover a nine-point Perles configuration. Each normalized base has exactly one placement of type 6797. The two possible base roots give projectively equivalent unlabelled bases. These facts give one unlabelled ten-point orbit in every field containing a root of t² = t+1. Alternatively, the conjugating matrix with columns (1,1−t) and (1−t,1) also preserves the added direction [1:−1:0]. [Base normalization and root equivalence](../../free-perles/orbits/README.md) · [Placement table](../README.md) · [Deletion multiplicities](../subsets/README.md)

## Reading the abstract group from the five affine points

Label the affine points by the residues 0 through 4 modulo 5, in this order.

| Index | Coordinates |
|---:|---|
| 0 | (0,0) |
| 1 | (1,0) |
| 2 | (t,1) |
| 3 | (1,t) |
| 4 | (0,1) |

The five points on the horizon give directions (1,0), (0,1), (1,t), (t,1) and (1,−1). All nonzero triple determinants in this chart have norm ±1, so specialization at a root in any characteristic preserves the entire incidence pattern. The pair of indices i,j has the same direction as k,l exactly when i+j = k+l modulo 5. For each direction the two pairs with that sum cover four affine points. The missing point is the midpoint index (i+j)/2 modulo 5. These index operations take place in F₅ in every realization characteristic.

Every abstract incidence symmetry permutes the affine indices and preserves the midpoint relation. Subtract the image of 0 from that permutation to obtain f with f(0)=0. Taking the midpoint of 0 and 2x gives f(2x)=2f(x). Applying this identity to an arbitrary midpoint then gives f(x+y)=f(x)+f(y). Because 1 generates the additive group of F₅, every symmetry has the form i ↦ ai+b with a nonzero modulo 5. Conversely, all twenty such permutations preserve the partition into directions and thus all the incidences. The images of the ten points are determined by the images of the five affine points.

## Which permutations come from projectivities?

A projectivity stabilizing the configuration preserves the unique five-point line, so in these coordinates it acts by an affine map. The translation i ↦ i+1 is realized in every characteristic by (x,y) ↦ ((t−1)x−y+1,x). Negation i ↦ −i is realized by swapping x and y. These two maps generate the dihedral subgroup of order 10.

It remains to test the multiplier 2, which generates the group of nonzero residues modulo 5. It fixes index 0 and sends the two basis points of indices 1 and 4 to indices 2 and 3. Thus its only possible affine matrix has columns (t,1) and (1,t). To send index 3 to index 1 it must satisfy 2t = 1 and t²+1 = 0. Together with t² = t+1 these imply t = −2 and characteristic 5. In characteristic 5, t = 3 works on all five points, so the full group of twenty acts. In every other admissible characteristic the dihedral subgroup already has index two in the abstract group, and the missing multiplier excludes the full group. Dividing the abstract group order by the projective stabilizer order gives the stated label-preserving class counts.

## Replay

Run `python action.py` with standard Python 3, or `python action.py /path/to/r03n10.txt.xz` to verify the label mapping and all 120 triples against the original archive. The verifier checks the five directions, all 120 permutations of the affine indices and the unique possible affine map for each incidence symmetry. For multipliers 2 and 3, the gcd of the integer norms of the coordinate errors is exactly 5 for every translation, and every error vanishes modulo (5,t−3). For multipliers ±1 all errors vanish identically. [Exact verifier](action.py) · [Original catalogue file](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz)

OpenAI Codex prepared this certificate. A separate GPT-6.2 Astra researcher independently checked the chord partition, the incidence permutations and the arithmetic obstruction for all characteristics.
