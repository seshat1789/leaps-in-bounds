# Saturation throughout the integral-head equality family

Take the fixed 496-point core in eight head and three tail coordinates, with each center of length two and pairwise inner products at most two. The four matched pairs of head coordinates, numbered from zero, are (0,6), (1,4), (2,5), and (3,7). Add all sign choices on each matched pair with each tail ±√2 fᵢ, and twelve pure tails √2(±fᵢ ± fⱼ), i < j, for an orthonormal tail frame f. Every frame giving a packing yields a saturated 604-point configuration, even against additional centers with arbitrary real heads. The following quantitative bound is uniform in the frame.

Let P contain all real vectors z satisfying z·c ≤ 1 for every length-two center c. Then ‖z‖² ≤ 80197/90000 throughout P. An additional length-two center would yield a unit vector in P on dividing its coordinates by two. Equivalently, on the unit sphere the angular covering radius is at most arccos(150/√80197), strictly below 60°.

Write x₁ ≥ ⋯ ≥ x₈ for the sorted absolute head coordinates of z and w = ‖tail(z)‖/√3. For tail magnitudes a ≥ b ≥ c in the frame f, the pure-tail constraints give √2(a+b) ≤ 1. Since a²+b²+c² ≤ (a+b)², this gives w ≤ 1/√6 ≤ 41/100. In the mixed core choose the original tail axis having largest absolute projection. Its projection has magnitude at least w. The eight signed head triples in this layer each give the sum of their three head magnitudes plus w ≤ 1. Their head degrees are three, hence 3Σxᵢ + 8w ≤ 8. The head axes give 2x₁ ≤ 1.

Three more inequalities follow from the support incidences of the pinned core. These incidences are checked directly by the accompanying script, including the presence of every sign pattern on every support.

* For any two head positions, at least five of the six other positions occur with both in some head quadruple or mixed triple. Thus the positions of x₁ and x₂ occur with at least one of the positions of x₃ and x₄, and x₁+x₂+x₄ ≤ 1.
* If the first two positions are unmatched, every mixed layer contains a triple covering both. If they are matched, their signed fiber includes a tail along the f axis with largest absolute projection, which contributes at least √2w. In either case x₁+x₂+w ≤ 1.
* Every five head positions contain a triple in each layer. Using the top five in the chosen layer gives x₃+x₄+x₅+w ≤ 1.

These six inequalities and nonnegativity in the nine coordinates (x₁−x₂,…,x₇−x₈,x₈,w) define a bounded polytope containing all the sorted data. Its convex objective Σxᵢ²+3w² attains its maximum at a vertex. If exactly k coordinates are positive at a vertex, the six inequalities must have k linearly independent tight restrictions on that support. Enumerating all choices of k tight inequalities and k positive coordinates, for k from zero to six, gives 5,005 systems. Rational elimination and filtering yield a maximum of 80197/90000 on the relaxation. This bound proves saturation without requiring equality for any frame.

Replay with `python -B uniform.py` from this folder. The program reads the source certificate from the parent research tree, pins its SHA-256, verifies the original 604 norms and all 182,106 pair constraints, and enumerates both the required incidences and vertex systems using the Python standard library.
