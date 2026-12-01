# Four separate collinear triples on ten projective points

The four distinct triple lines give a linear hypergraph on ten labels. Two lines share at most one label. There are 14 such incidence patterns up to relabeling. A single line of four points contributes four zero determinants by itself and is classified [separately](../four-collinear).

Across the 242 certified uniform nonrealizable ten-point types, 151,324 ways of imposing one of the 14 patterns preserve a strict biquadratic-final-polynomial contradiction. Up to projective equivalence these give **63,322 nonrealizable signed types and 632,800 nonrealizable affine markings**. The output lists all their full signed representatives, their source uniform types and the discarded bracket positions. Whether other types in these incidence patterns are realizable is a separate witness calculation.

## Replay

Keep the sibling source folders together, then supply the pinned archive from [one-triple](../one-triple). The replay uses Python 3 and Node.js. The [three-triple package](../three-triple-obstructions) verifies the original signed polynomial certificates. The [projective-frame algorithm](../long-flat) supplies a canonical chirotope and counts the marking orbits.

    python replay.py --seeds ../one-triple/seed-proofs.jsonl.gz --cache OUTPUT

For each admissible set of four collapsed triples, check every bracket factor on either side of the comparisons and verify that a strict inequality survives. Each zero triple contracts adjacent rays in the pencil of every one of its labels. The collapsed pairs at a common pencil are disjoint, so they can be contracted together. The program generates the 14 incidence shapes by encoding each point as the subset of the four lines through it, and minimizing over all 24 permutations of the line labels. The individual projected streams and their SHA-256 commitments are included in the replay checks.

## Independent resolution argument

For at most six distinct ordinary triple lines in a real projective configuration, every possible choice of signs for their zero determinants can be realized by a sufficiently small perturbation that preserves the originally nonzero signs. Each triple line has a point on at most two triple lines. Otherwise the three points of that line would lie on six distinct other lines. Assign each triple line to one such point.

Work in an affine chart around each chosen point. The differential there of an incident triple determinant is a nonzero covector whose kernel is the tangent direction of that line. At a point incident to two triple lines, these covectors are linearly independent. Choose a velocity at each assigned point so it contributes the prescribed first variation to each triple assigned to it and contributes zero to any other incident triple. Summing the point velocities therefore gives the prescribed derivative for every zero determinant. A sufficiently small common time step gives all prescribed signs and preserves every previously nonzero sign. In particular any projection of a nonrealizable uniform word to this family is itself nonrealizable.

OpenAI Codex with GPT-6.2 Astra researchers prepared and checked the calculation.
