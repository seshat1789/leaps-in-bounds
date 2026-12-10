# The 1,106-point core permits exactly 48 further kissing centers

Let the core consist of the 816 horizontal four-support rows, the 288 middle-layer rows, and the two vertical poles of the rational 1,154-center witness. Every unit vector compatible with these 1,106 fixed centers lies within angular distance strictly less than 30 degrees of one of the 48 unit directions

    (±5 eᵢ, ±2)/√29,     1 ≤ i ≤ 12,

where the two signs are independent. If two proposed new vectors lay in the same cap, their mutual angular distance would be less than 60 degrees. Every mutually compatible extension therefore has at most 48 new vectors. The known rational 48-vector extension attains this bound. This certifies the optimum for this fixed core in the continuous sphere.

## Bound outside the caps

Sort the magnitudes of a proposed point's twelve horizontal coordinates as y₁ ≥ ... ≥ y₁₂ ≥ 0, and let z be the magnitude of its last coordinate. Write L=∑yᵢ and Sₖ=∑_{i≤k}yᵢ. Impose the auxiliary halfspace

1. 15y₁+6z ≤ 14.

The following six inequalities hold for every point compatible with the core:

2. 2z ≤ 1.
3. 4S₉ ≤ 9.
4. L−2S₃+2z ≤ 2.
5. 2S₅−L+2z ≤ 2.
6. y₁+y₃+y₄+y₁₂ ≤ 1.
7. y₁+y₂+y₇+y₁₀ ≤ 1.

The poles give inequality 2. All sixteen sign choices occur on each of the 51 horizontal four-coordinate blocks, so magnitudes on a block sum to at most one. For each of the 220 nine-subsets, the auxiliary file gives a nonnegative rational combination of contained blocks covering every coordinate exactly once. Their four-element sizes force the sum of coefficients to equal 9/4, which gives inequality 3.

For each choice of height sign, the 144 middle-layer sign words cover every twelve-bit word within three bit changes; they also realize all 32 patterns on every five-coordinate subset. Choose a matching-height word disagreeing with the proposed horizontal signs in at most three places. Its signed horizontal coordinate sum is at least L−2S₃. Next choose a matching-height word agreeing on the five largest coordinates. Its signed sum is at least 2S₅−L. The middle centers' horizontal magnitudes are 1/4 and their vertical magnitude is 1/2, giving inequalities 4 and 5.

Fix the coordinate of the greatest magnitude. For any three other coordinates there is a horizontal block through the fixed one containing at least two of the three. Apply this to ranks 2 through 4. The smallest possible sum of two of them is y₃+y₄, and the fourth block entry is at least y₁₂. This gives inequality 6.

Fix the two largest coordinates. The blocks through this pair supply at least four disjoint pairs among the remaining ten coordinates. At least three of the ranks 3 through 7 belong to those pairs, because at most two of the ten are unpaired. At most two of these three can have partners outside ranks 3 through 10, by disjointness. Thus a pair has one entry of magnitude at least y₇ and the other at least y₁₀. Its block gives inequality 7.

## Exact maximization and conclusion

For these seven inequalities the maximum of ∑yᵢ²+z² is exactly **125/128**. The replay uses the nonnegative sorted gaps yᵢ−yᵢ₊₁ (y₁₃=0) and z. A vertex with k positive variables requires k independent tight row equations on their support; otherwise it can be perturbed in both directions. The polytope is bounded and convex, and the squared norm takes its maximum at a vertex. There are 77,520 choices of supports and active equations, including the origin. Exact integer elimination and comparisons find 520 feasible bases, allowing repeated vertices. For example, the maximum occurs at z=1/2 and sorted horizontal magnitudes (3/8,5/16,5/16,5/16,5/16,5/16,5/16,0,0,0,0,0).

Thus a unit vector compatible with the core must have 5y₁+2z > 14/3. Choose the cap direction with its coordinate of greatest horizontal magnitude and both signs matched. Its dot product with the unit vector exceeds 14/(3√29), which exceeds √3/2 because 784 > 783. This proves the claimed strict angular bound.

From this directory run:

    node core.cjs

The replay uses built-in Node.js libraries. It checks the source witness SHA-256, each required family of signs and support incidences, the 220 exact fractional covers from nine_covers.json, and the entire convex maximization. The tilted extension vectors are unused in the inequalities. For a different file layout one may pass the source witness as the first argument; the script locates the auxiliary covers relative to itself.

OpenAI Codex derived and verified this fixed-core statement.
