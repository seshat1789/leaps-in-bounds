# Positive stress on the 1,106-point core and the jamming implication

Use the integer coordinates pᵢ with squared norm 16 obtained by dividing the original certificate coordinates by 11 and retaining the core. The 59,568 contacting pairs have pᵢ·pⱼ=8. For each undirected contact {i,j}, the supplied positive integer weight wᵢⱼ satisfies, at every vertex,

    ∑ⱼ wᵢⱼ (2pⱼ−pᵢ) = 0.

Run `node stress.cjs` to check the equilibrium weights. The program expands the weights using 32 explicitly checked symmetries and checks all 14,378 scalar equilibrium identities at the original 1,106 vertices using integers. The 3,360 orbit weights range from 94,384 to 1,715,024. The weights were found by projecting onto the space of equilibrium stresses and then recovering strictly positive integer weights. The verification requires only the integer witness, the actions and weights files, and Node.js built-in libraries.

## From infinitesimal bars to a locally isolated code

A feasible first-order velocity field u has pᵢ·uᵢ=0 and pᵢ·uⱼ+pⱼ·uᵢ≤0 on contacts. Pairing all equilibrium equations with uᵢ and summing gives

    0 = 2 ∑_{i<j, contact} wᵢⱼ (pᵢ·uⱼ+pⱼ·uᵢ).

All summands have the same weak sign and strictly positive weights. Thus every contact derivative vanishes. The separate exact bar-rank certificate has rank 14,300 out of 14,378 real coordinate variables, leaving nullity 78. A nonzero minor modulo 3 remains nonzero over the rationals and reals. The 1,106 points span all thirteen dimensions, so the velocities uᵢ=Apᵢ from skew-symmetric real 13-by-13 matrices form a 78-dimensional subspace of the bar kernel. Consequently every feasible first-order velocity is an infinitesimal rotation.

For completeness, suppose there were noncongruent feasible labelled tuples approaching the original P. For each tuple Q, choose an orthogonal image of P minimizing the sum of squared displacement distances; a minimizer exists by compactness. Apply its inverse to Q, so P itself is a minimizing image, and set ε=||Q−P|| in the product Euclidean norm. Then ε>0 tends to zero. A subsequence of U=(Q−P)/ε converges to a unit product vector u. Expanding each fixed squared norm and each active inner-product inequality, dividing by ε and passing to the limit gives the tangency and contact conditions above. On the other hand, for any skew A the function ||Q−exp(sA)P||² is minimized at s=0. Differentiating gives ∑ᵢ(Qᵢ−pᵢ)·Apᵢ=0 exactly. Hence u is orthogonal to the entire infinitesimal rotation space. It belongs to this same space by the rank and stress argument; this contradicts its unit norm. Thus P is locally isolated modulo orthogonal transformations. The proof also works with SO(13), which is compact, if congruence is restricted to rotations.

For unlabelled configurations with the same number of points, sufficiently small neighborhoods of the distinct core centers are pairwise disjoint. Convergence as sets allows a unique matching to these neighborhoods and gives labelled convergence. The isolation result therefore applies to the unlabelled core as well.

Cohn, Jiao, Kumar and Torquato, “Rigidity of spherical codes” (2011), Section 2, gives the general infinitesimal-jamming framework. They list the 13-dimensional value 1,154 and attribute it to Zinoviev and Ericson. Their reported record-code rigidity results for dimensions four through twelve do not identify the 1,106-point core considered here. https://doi.org/10.2140/gt.2011.15.2235

OpenAI Codex constructed and verified this stress certificate.

## Exact bar rank

Run `python bar_rank.py` with standard Python 3. It reads `rigid-seed.json` and the submitted witness. Divide each nonzero integer point pᵢ by its coordinate gcd gᵢ, writing qᵢ=pᵢ/gᵢ. Write the velocity as gᵢwᵢ. Dividing the tangency equation by gᵢ² and a contact equation by gᵢgⱼ gives qᵢ·wᵢ=0 and qⱼ·wᵢ+qᵢ·wⱼ=0. Thus the integer system in the checker is equivalent over the reals.

For 326 specified centers the checker reduces these rows modulo 3 by exact Gaussian elimination. The rank is 4,160, leaving 78 dimensions. The points span 13 dimensions, so all 78 infinitesimal rotations are independent. Since a minor nonzero modulo 3 is nonzero over the reals, every motion of this seed satisfying the bar equations is a rotation. Subtract that rotation. A remaining center now has zero velocity whenever its position and its already fixed contact neighbors span 13 dimensions. Two such rounds fix 768 and then 12 additional centers. The kernel on all 1,106 centers consists exactly of rotations.

## Consequence for continuous rearrangements

Passing to configurations modulo common orthogonal motions, the core is an isolated point. Its class is also closed because its orthogonal orbit is compact. A continuous path of feasible configurations starting at this core stays in its congruence class. Consequently any continuous rearrangement of the complete packing that keeps every sphere touching the central sphere still contains a congruent copy of the core. The [fixed-core upper bound](core.md) limits that rearranged configuration to 1,154 spheres.

## Moving all 48 added centers independently

Although the core is collectively jammed, all 48 added centers can release their contacts. With the core fixed, the resulting configurations contain an open subset of the product of 48 copies of the unit 12-sphere. Its dimension is 576. The fixed, labelled core spans thirteen dimensions, so quotienting by rotations removes no parameters from this family.

Write an added unit vector as p = (2s uᵢ, 22t)/44 with independent signs s and t. Choose the first coordinate k of the next four-coordinate quaternion block, cycling through the three blocks. The horizontal unit vector q = t eₖ is perpendicular to p. Move all added points simultaneously along p(θ) = cos(θ)p + sin(θ)q for 0 ≤ θ ≤ 2 arctan(1/64). The original positive-height pole contact opens as θ grows. Two centers with the same horizontal vector and opposite heights choose opposite q, giving dot product cos²(θ)/2 − sin²(θ). All other pairs involving an added center start strictly below 1/2. Their original coordinates and the bound sin(θ) ≤ 1/32 give strict inequalities throughout the path; the script checks these bounds for each pair.

The endpoint has rational coordinates because its cosine and sine are 4095/4097 and 128/4097. All 59,568 core contacts persist in every continuous rearrangement starting here. The endpoint attains exactly this many contacts, proving that it is the minimum over the path component. The exact minimum of 1/2 minus the inner product over the 54,216 pairs involving an added center is 1/4097. Small independent movements of the 48 centers therefore preserve every separation inequality. In particular every center can move through a Euclidean chord of less than 1/8194 independently on its unit sphere around the endpoint.

Run `python mobility.py` to check the entire arc, the endpoint, the release of all 72 affected contacts, and the rank of the fixed core. OpenAI Codex derived the arc and verified it independently by integer arithmetic.

## A three-coordinate rational realization

There is a shorter explicit realization of the strict 48-point extension. Leave the 1,106 core centers at unit norm. For i modulo 12 and independent signs s and t, add (58s eᵢ + 6t eᵢ₊₁, 33t)/67. The identity 58²+6²+33²=67² gives unit length. The absolute horizontal coordinate sum is 64/67, so the dot products with the horizontal layer, the adjacent layers and the poles are at most 32/67, 65/134 and 33/67, respectively. All are strictly below 1/2.

Two new points on different main axes overlap in at most one horizontal coordinate, giving numerator at most 58·6 + 33² = 1437 over 67². On the same axis the largest numerator for distinct signs is 58²−6²−33²=2239. This gives minimum clearance 11/8978 for every pair involving an added point. The whole configuration has common denominator 268. Run `python sparse.py` to check every pair, or `python sparse.py vectors.txt` to write the integer rows. OpenAI Codex found the triple by searching integer points on a sphere subject to the separation inequalities.

In the specific cyclic template (as eᵢ + bt eᵢ₊₁, ht)/D with positive integers a,b,h, the smallest denominator for strict separation is 67, and the smallest common denominator with the fixed core is 268. The complete conditions are a²+b²+h²=D², a+b<D, 2h<D, D²<4a²<3D², and 2(ab+h²)<D². The central four-blocks realize every sign on every pair of coordinates, giving necessity of the horizontal sum bound. The pole and pairs on the same axis give the height and squared-a bounds. On successive axes the maximal numerator is ab+h². The adjacent-layer inequalities follow from the horizontal sum and height bounds. Run `python denominator.py` for the exhaustive integer check. Every common denominator at most 268 is covered because D cannot exceed it. This minimum is specific to the displayed template and the fixed core.

## Minimum total support of an optimal rational extension

In the displayed coordinate basis, the 48 added rational unit vectors of any maximum extension use at least 120 nonzero entries in total. The [core theorem](core.md) places each vector in at least one of the 48 open caps and allows at most one vector per cap. With 48 vectors, every cap contains one and each vector belongs to exactly one. A zero height would put a vector in both caps with the same signed horizontal axis. A tie for greatest horizontal magnitude would also put it in two caps. Each center therefore has nonzero height and a unique signed dominant horizontal coordinate. For every signed horizontal axis there are exactly two centers, one at each height sign.

If these two centers each had only two nonzero coordinates, they would lie on the same vertical great circle on the same side of the vertical axis. The poles impose |t| ≤ 1/2, so the two latitude magnitudes are each at most 30 degrees. Their required angular distance of at least 60 degrees forces both magnitudes to equal 30 degrees. Each horizontal coordinate would then have magnitude √3/2, impossible for a rational vector. Each of the 24 signed-axis pairs thus uses at least five entries.

The minimum 120 is attained by an antipodal extension with strict clearance. For i modulo 12 and independent signs s,t, use (209s eᵢ,120t)/241 when st=1, and (104s eᵢ+15t eᵢ₊₁,60t)/121 when st=−1. This gives 24 vectors with two nonzero entries and 24 with three. Run `python minimum_support.py` to check the coordinates, support, antipodality and every pair exactly.
