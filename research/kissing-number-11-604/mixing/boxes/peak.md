# Exact covering radius from a local inequality and an interval certificate

Take the first 496 rows of Station's third construction and the last 108 of its first. Coordinates in the archive have norm 2. Divide by two to form the unit code C. We prove that the greatest squared norm in the polar body

    P = {x : c·x ≤ 1/2 for every c in C}

is q = 11/8 − 4√2/9. In particular every unit direction has inner product at least 1/(2√q) with some code point. The largest distance from a unit direction to its nearest code point on the sphere is arccos(1/(2√q)).

## Coordinates and symmetries

The checker determines the eight head coordinates by the axial rows. It verifies independent sign changes of these eight coordinates. Using permutations of the four distinguished pairs and possible swaps within each pair, it verifies that any given head coordinate can be moved to the first position with either a simultaneous tail negation or the identity on the tail. These are symmetries of the actual mixed code. We may therefore take all head coordinates nonnegative, the first one largest, and the first tail coordinate nonnegative.

Use the signs (+,−,−) on the three tail coordinates in increasing archive order. In these signed coordinates write x = (h,t). Put α = (4−√2)/12 and β = √2/4. The proposed extremum x₀ has all eight head entries α and all three signed tail entries β. Substitution gives ‖x₀‖² = q. The checker verifies all 604 polar inequalities there and finds 27 equalities.

## A neighborhood of the extremum

The 24 tight triples have inequalities Hh + Et ≤ 1. Each row of H indicates three head positions, and E indicates that triple's one tail coordinate. There are eight triples in each of the three layers. The checker verifies that each head position appears three times per layer and that each pair of heads from different distinguished pairs occurs three times overall. Each pair within a distinguished pair occurs zero times. Consequently

    HᵀH = 9I + 3A,

where A is the adjacency matrix of the complete four-partite graph with two vertices per part. For every vector v, vᵀAv is the square of the coordinate sum minus the sum of the four squared pair sums, so vᵀAv ≥ −2‖v‖². Therefore ‖Hv‖² ≥ 3‖v‖². Also EᵀE = 8I.

Write u=h−α1 and v=t−β1. The triple slacks are s=−Hu−Ev ≥ 0, with sum

    L = 24 − 9∑hᵢ − 8∑tⱼ.

The other three tight rows bound the pairwise sums of coordinates in the orthogonal tail frame F. The checker verifies F1=1, Fᵀ1=1 and the presence of the three rows. Write w=Fv. Each quantity aᵢ=−wⱼ−wₖ, with {i,j,k}={1,2,3}, is nonnegative. Their sum is B = 6β − 2∑tⱼ. Then wᵢ=aᵢ−B/2, giving

    ‖v‖² = ∑aᵢ² − B²/4 ≤ 3B²/4.

By the triangle inequality, √3 ‖u‖ ≤ ‖s‖ + √8 ‖v‖ ≤ L + √6 B. Thus

    ‖u‖² + ‖v‖² ≤ (L+√6 B)²/3 + 3B²/4 ≤ (L+3B)²/3.

The linear term in the norm expansion has the opposite sign. Specifically,

    −2 x₀·(u,v) = (2α/9)L + (β−8α/9)B.

Since 7/5 < √2 < 3/2, the coefficients exceed 1/24 and 1/8, respectively. If 0 < L+3B ≤ 1/8, the quadratic term is at most (L+3B)/24, and ‖x‖² is strictly below q. If L+3B=0, both deviations vanish. This proves the claimed bound and uniqueness throughout the neighborhood.

## The rest of the polar body

When L+3B ≥ 1/8 we have

    9∑hᵢ + 14∑tⱼ ≤ 24 + 9√2/2 − 1/8.

For the right-hand side use the larger rational value obtained with 577/408 in place of √2. In the original polar inequalities use 1393/985 < √2. This is a relaxation because every row involving √2 also occurs with the opposite irrational part, and the pair is equivalent to an absolute-value bound. The head axes give hᵢ ≤ 1/2. For the tail, in the orthonormal frame each pair of absolute coordinates sums to at most 1/√2. Squaring these three inequalities and adding gives ‖t‖² ≤ 3/4. All original tail coordinates therefore lie in [−1,1].

The remaining certificate is a binary subdivision of this bounded box. If the true endpoints are ℓ and r and the relaxed inequalities are Ax ≤ b, then for any nonnegative vector λ,

    ‖x‖² ≤ λ·b − ℓ·r + ∑ⱼ max(dⱼℓⱼ, dⱼrⱼ),    d = ℓ+r−Aᵀλ.

This follows by summing (xⱼ−ℓⱼ)(xⱼ−rⱼ) ≤ 0. The certificate stores integer bisection indices or sparse lists of nonnegative multipliers scaled by 2³⁴. The verifier splits both closed halves of every box and checks every leaf using integer arithmetic, with no numerical optimizer in the verification path.

The resulting upper bound is strictly below 746460/1000000, which is below q by squaring the positive quantities 11/8−746460/1000000 and 4√2/9. This completes the proof outside the neighborhood. The symmetries give all 256 independent head signs and exactly two tail sign patterns, (+,−,−) and (−,+,+). Hence there are exactly 512 farthest directions after normalization, each with 27 nearest centers.

The 13,133-node binary tree has 6,567 leaves. The largest certified upper bound outside the neighborhood is 25646095699/34359738368. Run `python check.py ../station.npz` in this directory.
