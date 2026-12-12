# All maximizing extensions with integral head coordinates

Fix the 496-point Bianchi core in the length-two coordinates of Appendix B. Suppose all added points have integral first eight coordinates and arbitrary real last three coordinates. Every extension to 604 points consists of the same sixteen signed head pairs, each supplied with the same six rotated tail axes, together with the twelve vertices of a cuboctahedron in that tail frame. Precisely the orthogonal matrices U with max |Uᵢⱼ| ≤ 1/√2 give valid completions.

The [108-point bound](result.md) splits the allowed additions into pure tails, singleton heads with cube-corner tails, and sixteen signed-pair fibers with tails of length √2. At equality the four head blocks supply 24 points apiece and there are 12 pure tails. A signed-pair fiber consists of pairwise nonacute vectors, at most six. Equality forces three orthogonal antipodal pairs.

## What one full fiber forces

Choose axes in the tail space so that the six fiber tails are ±√2 eᵢ. For a pure tail of length 2, put y = t/√2. Its compatibility with the fiber says |yᵢ| ≤ 1, while ‖y‖² = 2. Two distinct pure tails must have y·y′ ≤ 1.

In the positive octant, y belongs to the unit cube cut by ∑yᵢ ≥ 2 because yᵢ ≥ yᵢ². This cut cube is the tetrahedron with vertices (1,1,1) and the permutations of (0,1,1). More explicitly, its barycentric weights are ∑yᵢ−2 at (1,1,1) and 1−yᵢ at the vertex with coordinate i zero. Every pair of these tetrahedron vertices has inner product at least 1, and (1,1,1) has inner product at least 2 with every point of the tetrahedron. Hence the inner product of two points in the same closed octant is strictly greater than 1 if either has ∑|yᵢ| > 2. Equality ∑|yᵢ| = 2 requires each |yᵢ| to be zero or one and exactly two to be one.

The 12 special points with two nonzero coordinates correspond to the 12 edges of the cube of signs. Every other point lies in the interior of a unique sign octant, indexed by a cube vertex. An interior point excludes the three edge points incident to that vertex and excludes every other interior point in its octant. For a nonempty set S of occupied vertices, at least 3|S|/2 cube edges are incident to S by counting degrees. There are then at most 12−3|S|/2+|S| < 12 pure points. Thus a full set of 12 must be the cuboctahedron, with original tails √2(±eᵢ±eⱼ) for i < j.

Any tail v of a point with nonzero head must now satisfy |vᵢ|+|vⱼ| ≤ √2 for all pairs. Writing a ≥ b ≥ c for its absolute coordinates gives

    ‖v‖² ≤ a² + 2b² ≤ (a+b)² ≤ 2.

The middle inequality is strict if b > 0. This rules out the length-√3 singleton tails, and every length-√2 tail must lie on one of the six axes already specified.

## Existence of a full fiber

If every fiber had at most five points, together they would supply at most 80. The 96 additions with nonzero head would then require at least 16 singleton points. At most two singletons can share a cube corner because their signed head vectors must have inner product at most −1. Consequently exactly two occupy each of the eight corners. In the original core coordinates every pure tail t would obey s·t ≤ 2 for all eight sign vectors s. Thus ‖t‖₁ ≤ 2 = ‖t‖₂, forcing t onto a coordinate axis. There are only six possible pure axes. This contradicts the required twelve.

Some fiber therefore reaches six. The preceding argument excludes singletons and fixes all tail directions. All sixteen fibers must reach six because together they supply 96 points. Undoing the change of tail frame gives the claimed family.

## Admissible rotations

Each of the three mixed core layers contains a triple meeting any designated pair in precisely one position. The signed core rows include both signs on that head and on the tail coordinate. Compatibility with every rotated fiber requires 1 + √2 |Uᵢⱼ| ≤ 2 for every i,j. Conversely these inequalities suffice. A core triple meets a designated pair in at most one position, a pure-head block in at most two, and a pure tail contributes at most √2(|Uᵢⱼ|+|Uᵢₖ|) ≤ 2 against a mixed core row by Cauchy–Schwarz. Within the 108 added points the common rotation preserves the already checked Gram matrix. This proves necessity and sufficiency.
