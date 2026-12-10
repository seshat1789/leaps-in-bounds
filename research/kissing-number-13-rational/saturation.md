# The 1,154 fixed centers admit no further kissing point

Use unit vectors. A candidate point (x,t) has horizontal part x in twelve dimensions. Each of the 1,154 centers v imposes the polar inequality v·(x,t) ≤ 1/2. Every point satisfying all these inequalities obeys

    ||x||² + t² ≤ 4711/4840 < 1.

Consequently this particular 1,154-center arrangement is saturated. The statement concerns adding one center while keeping all existing centers fixed.

## Seven linear inequalities in one ordered region

Set z=|t| and let y₁ ≥ ... ≥ y₁₂ ≥ 0 be the magnitudes of the horizontal coordinates in decreasing order. Every polar point satisfies

1. y₁+y₂ ≤ 1.
2. 2z ≤ 1.
3. y₂+y₃+y₄ ≤ 1.
4. y₄+y₅+y₆+y₇ ≤ 1.
5. 11y₁+7z ≤ 7.
6. ∑ᵢ yᵢ − 2(y₁+y₂+y₃) + 2z ≤ 2.
7. 4(y₁+...+y₉) ≤ 9.

For constraints 1, 3 and 4, every horizontal block supports all sixteen sign choices with nonzero entries of magnitude 1/2. The magnitudes on that block therefore sum to at most one. Among the 51 blocks, every two-coordinate subset is contained in some block, every four-coordinate subset meets some block in at least three, and every seven-coordinate subset contains a block. Applying this to the largest two, four or seven magnitudes proves the three inequalities. The two vertical poles give constraint 2.

For constraint 5, the tilted centers have horizontal parts ±uᵢ/22 and vertical values ±1/2 with independent signs. Consequently |uᵢ·x| ≤ 11(1-z). The twelve rows of U=(uᵢ) are orthogonal with squared norm 363, so x=UᵀUx/363. The absolute entries in each column sum to 21, giving ||x||∞ ≤ 21·11(1-z)/363 = 7(1-z)/11.

For constraint 6, take the height-sign class of the middle centers matching the sign of t, choosing either class if t=0. Their horizontal entries have magnitude 1/4 and the last entry has magnitude 1/2. The sign words of these centers cover all twelve-bit words within Hamming distance three. Choose a word matching the signs of x except on at most three coordinates. The horizontal dot product is at least one quarter of ∑ᵢ yᵢ − 2(y₁+y₂+y₃). The full dot product is at most 1/2, proving constraint 6.

For constraint 7, every nine-coordinate subset S admits a fractional cover by horizontal blocks entirely in S. The supplied nonnegative rational weights give total weight one at each coordinate of S. Adding the corresponding block inequalities bounds the sum of magnitudes on S by the sum of the weights, exactly 9/4 because each block covers four coordinates. This works for the coordinates of the largest nine magnitudes.

## Exact maximization and replay

Use the twelve nonnegative gaps gᵢ=yᵢ−yᵢ₊₁, setting y₁₃=0, together with z≥0. The seven inequalities above define a bounded polytope in these thirteen variables. The squared norm is convex, hence reaches its maximum at a vertex. At a vertex with k positive variables, k of the seven inequalities must restrict to independent tight equations on their support. Otherwise a nonzero null vector gives a two-sided feasible perturbation. Therefore k≤7, and all vertices occur among the 77,520 choices of support and active equations, including the origin.

Run with Node.js built-in libraries:

    node saturation.cjs

The script reads 1154.txt in the same directory by default. To specify another path, pass the identical witness file as its first argument. Place nine_covers.json beside the script. It checks the SHA-256 of the witness, all seven inequality derivations' finite inputs, then solves every candidate basis by exact integer elimination. It returns 562 feasible bases counting the origin and allowing repeated vertices. The exact maximum of the relaxation is 4711/4840.

OpenAI Codex derived this proof from the rational realization of the Zinoviev–Ericson bound.
