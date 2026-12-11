# A second proof of the covering radius by rational boxes

Let the polar body consist of all real vectors whose inner product with each unit center is at most 1/2. Each unit center has the form (P + √2 Q)/6 with P,Q integral. The verifier reconstructs the 604 rows from Appendix B. Independent signs on the first eight coordinates, a joint sign on the last three, and permutations transitive on the first eight positions all preserve the point set. Consequently it suffices to take nonnegative head coordinates with the zeroth largest and the first tail coordinate nonnegative.

The head axes give an upper bound of 1/2 on all head coordinates. In an orthonormal basis for the three tail coordinates, the pure-tail centers imply |zᵢ|+|zⱼ| ≤ 1/√2 for every pair. Squaring these inequalities and summing gives 2‖z‖² ≤ 3/2. The intervals [−1,1] thus contain each tail coordinate in the original basis. For every row involving √2 the corresponding row with Q negated also occurs. Replacing √2 by 41/29 weakens each such pair of inequalities. The verifier checks 41² < 2·29².

## Interior bounds

All box endpoints are integers divided by D = 2²⁶. Write ℓ and u for the true endpoints of a box. For every point of the box,

    ‖x‖² ≤ (ℓ + u)·x − ℓ·u.

The certificate supplies nonnegative multipliers λ for relaxed inequalities Ax ≤ b. An upper bound is

    λ·b − ℓ·u + Σⱼ max(rⱼℓⱼ, rⱼuⱼ),   r = ℓ + u − Aᵀλ.

The checker evaluates this expression as an integer divided by D². Each ordinary leaf gives a strict bound below 3/4. The largest of those bounds is 805238423/1073741824. A bisection lists its coordinate, followed by two children that cover both closed halves. The checker verifies the complete tree and visits 6,496 bisections.

## Corners

Let T be one of the eight head triples supporting a polar point with its three nonzero entries equal to 1/2. The verifier derives these triples directly from the 604 rows. Write δ = Σᵢ∈T (1/2 − xᵢ). Each box assigned to T has Σᵢ∈T xᵢ > 87/70, hence δ < 9/35. When δ is positive, write dᵢ = (1/2 − xᵢ)/δ, so that the three nonnegative dᵢ sum to one.

For each coordinate j outside T, at least one signed four-support block contains j and a pair a,b of members of T. All signs occur. Its polar constraint implies |xⱼ| ≤ δ(dₐ+dᵦ). Take the minimum over the available pairs. On each of the six orderings of the three deficits, these minima are linear. The sum of their squares plus Σdᵢ² is convex there. It suffices to check the three vertices of each ordered simplex, where its largest one, two or three coordinates are equal and the rest vanish. The finite incidence checks give an upper bound of 35/9 in every case. Thus

    ‖x‖² ≤ 3/4 − δ + (35/9)δ².

This is strictly below 3/4 for 0 < δ < 9/35. If δ = 0, the same signed blocks force all coordinates outside T to vanish, and the corner attains 3/4. The checker covers every case with exactly 12 of these corner leaves. Taking account of the verified head signs and checking the eight triples against the source gives 64 signed extremizers. The radial function of the polar is 1/(2 max c·u) on a unit direction u, yielding covering cosine 1/√3.
