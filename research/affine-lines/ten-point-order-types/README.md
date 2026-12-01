# Abstract planar order types of ten points

There are **3,941,113,122** simple rank-three abstract planar order types on ten points, allowing collinear triples. The points are distinct and spanning. Relabelings and global reversal of all triangle orientations are identified. The count includes nonrealizable abstract order types. This is the ten-point entry in the convention of [Finschi’s point-configuration catalogue](https://finschi.com/math/om/?p=catpc) and [OEIS A063854](https://oeis.org/A063854).

The calculation independently reproduces the published unrestricted counts of **122,508** on eight points and **15,296,266** on nine, and the ten-point general-position count of **14,320,182**. The symmetry census also reproduces the total of **95,052,532** unmarked ten-point projective classes. [Finschi’s thesis, Table 7.1 and accompanying text](https://finschi.com/math/publ/2001-08-31_Finschi_A-Graph-Theoretical-Approach-for-Reconstruction-and-Generation-of-Oriented-Matroids.pdf#page=171) · [Projective catalogue](https://finschi.com/math/om/?p=catom)

## What is counted

Start with a projective reorientation class C and let H be its signed projective automorphism group. A choice of chamber in the dual projective pseudoline arrangement gives an acyclic reorientation. The topes with all signs reversed describe the same projective chamber. Relabeling two resulting order types is equivalent to an element of H mapping the two chambers. Thus the number of affine order types represented by C is the number of its chamber orbits. This convention treats a marked *chamber* differently from the marked *pseudoline* used in the affine line-arrangement census.

Let F(C) be the number of projective chambers. Euler’s formula gives F(C) = 1 + Σ(m−1), over all rank-two flats of size m, including ordinary two-point flats. The identity term in Burnside’s lemma for connected ten-point types is

    Σ F(C)/|H(C)| = 354,687,766,157/90.

The [identity replay](../order-type-identity) obtains this by enumerating one-point extensions of every class in the complete nine-point catalogue. For each marked extension, calling the old configuration P, the increment F(C)−F(P) is the number of distinct old directions seen from the added point. Reweighting normalized extensions by the signed parent group order counts each connected unmarked summand ten times, once for each possible distinguished label. The separate near-pencil has only nine rank-three deletions. Its signed group has order 36 and it contributes exactly one acyclic order type.

A second computation of the identity term uses point–flat incidences. At each point of a flat of size m, count (m−1)/m. Summing over the points gives exactly m−1 for each flat. After correcting the near-pencil, this gives the same ten-point identity term, 354,687,766,157/90, without using the parent chamber counts or the chamber increment. The nine-point test agrees as well. [Independent incidence receipt](../order-type-identity/flag-reference.json)

## Exhausting the nonidentity symmetries

For connected C of odd rank, each projective label automorphism has a unique signed lift preserving the chosen chirotope. Basis exchange forces a signed map acting identically on all labels to have constant sign on the connected matroid; the all-negative map reverses a rank-three chirotope. Every nontrivial finite group has an element of prime order. If a nonidentity symmetry fixes a label, deletion gives a symmetric nine-point parent and a compatible signed extension. A connected ten-point matroid has no coloop, so this deletion has rank three. The identity replay supplies all such candidates, including both signed lifts on a disconnected parent where applicable.

A fixed-point-free element of prime order has order two or five, the primes dividing ten. For an involution choose a swapped pair outside a fixed basis of three points, then delete the pair. Among five disjoint swapped pairs at least two avoid that basis. The remaining eight-point type has a signed symmetry consisting of four transpositions. Enumerate these symmetries and all single-point extensions. After reorienting the two new columns, the signs on old pairs with the second point are determined by those with the first. The eight brackets involving both new columns must obey the involution and the rank-two localizations at all nine pivots. This gives 51,752 signed candidate words from 44 parents and 53 old signed involutions. The [order-five replay](../order-five) independently finds 27 oriented projective classes with two 5-cycles.

To identify equivalent candidates, choose a point with an invariant pencil profile. Try all cyclic cuts and reversals of its groups of rays. A tied group is a collinear flat; after the pivot its remaining points have a linear order up to reversal. Try both orientations for each tied group. Normalize the homogeneous signs using the first projective four-point frame in each resulting ordering and retain the least complete signed word. Equal minima give the full signed automorphism group. Two distinct methods for computing chamber orbits were then applied to every representative. One enumerates chambers adjacent to rank-two vertices. The other constructs all lift automorphisms by mapping a single independent frame, enumerates sign vectors orthogonal to every signed circuit and counts their orbits. It also checks the strong Grassmann–Plücker sign relations for every representative.

The union has **53,999 connected symmetric types**. The group-order histogram is in [reference.json](reference.json). The sum of 1−1/|H| over the union is 4,906,637/180, which agrees exactly with the independent projective catalogue total after subtracting the connected identity mass and the single near-pencil. The complete nonidentity Burnside contribution for chambers is **12,414,733/90**. Including the near-pencil gives

    (354,687,766,157 + 12,414,733)/90 + 1 = 3,941,113,122.

## Replay from the original catalogues

Keep all sibling research folders together. Python 3, Node.js and a C# compiler are required. Supply Finschi’s eight-point rank-three HTML sign catalogue and the positive and negative nine-point FMM archives. Their normalized hashes and source links are in the [identity package](../order-type-identity). On Linux with Mono use `--csc mcs --mono`.

    python replay.py --eight EIGHT.html --positive r_n9r3.zip --negative n_n9r6.zip --cache OUTPUT --csc csc

If the identity package has already been replayed, supply its verified cache with `--identity-cache CATALOGUE` in place of the three source arguments. The resulting signed representatives, face counts, group orders and audit inputs are written to OUTPUT. No real coordinate realizability assumption enters the count.

OpenAI Codex with GPT-6.2 Astra researchers prepared and independently checked this computation.
