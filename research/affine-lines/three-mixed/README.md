# Three collinear triples with exactly one intersecting pair

Consider ten distinct projective points of rank three with exactly three collinear triples. Two triples share a point, and the third is disjoint from both. The abstract census has 3,490,467 projective types. Exactly **3,485,537 admit rational coordinates** and **4,930 are nonrealizable**. Distinguishing any of the ten labels gives 34,852,918 realizable affine types and 49,268 nonrealizable ones.

The shared point is unique. Deleting it leaves a nine-point parent with one collinear triple. Use the complete [nine-element catalogues](https://arxiv.org/abs/1204.0645) and retain extensions with two new dependent pairs that avoid every label of the old triple and do not meet. Signed extensions modulo parent automorphisms count the projective types because every isomorphism fixes the shared point. Its stabilizer gives the number of marking orbits on all ten points. An independent implementation counts fixed extensions and fixed labels by Burnside's lemma. The two enumerations agree in each of the 27,700 parents.

The [three-triple seed projections](../three-triple-obstructions) identify 4,930 forbidden signed types by exact determinant contradictions. The six other labels and the three on the old triple define many possible affine charts. For the witness search, place the unique shared point and one point of the isolated triple at infinity. Every listed collinearity then becomes a horizontal or vertical coordinate tie. Pick increasing integer abscissae, recover ties and strict orders from the chirotope, and express the remaining inequalities linearly in the gaps between consecutive ordinate levels. Try both coordinate axes and all three choices on the isolated triple. A floating-point simplex proposes the gaps. A separate exact checker verifies the signs of all 120 three-by-three determinants of every accepted integer matrix.

The classification has 3,484,924 rational types with trivial automorphism group and 613 with a group of order two. Their total reciprocal group order is 6,970,461/2. Every positive type has a signed matrix and every excluded type has a direct contradiction. Equivalently, for this shape realizability holds precisely when all eight uniform resolutions are realizable. To see the forward implication, move one private point in each collinear triple by a sufficiently small independent displacement.

## Replay

Keep the sibling research folders together. CATALOGUE is the derived parent-and-action cache of [abstract-census](../abstract-census), and PROJECTIONS is the output from [three-triple-obstructions](../three-triple-obstructions). Python 3, Node.js and a C# compiler with System.Numerics are required.

    python replay.py --catalogue-cache CATALOGUE --projections PROJECTIONS --cache OUTPUT --csc csc

On Linux with Mono use `--csc mcs --runner mono`. The output contains three coordinate streams, exact verification receipts and reference hashes. The classifier joins each excluded type by its full canonical signed word and checks that every obstruction is recovered exactly once. Numerical search alone plays no role in declaring a type nonrealizable.
