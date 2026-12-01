# Realizing ten projective points with one collinear triple

Exactly **2,437,321** projective types in this stratum are realizable, and all admit integer homogeneous coordinates. Their horizon orbits yield exactly **24,367,151** combinatorial types of nine real affine lines with one dependent projective triple. A complete independently checked integer witness family gives the lower count; the abstract census and separate infeasibility certificates give the matching upper count.

The companion rank-three census supplies all 2,439,773 abstract projective types with exactly one dependent triple, with 24,391,578 marking orbits. Its two sign archives include all 4,382 uniform nine-point parents. The separate obstruction replay excludes 2,452 of the ten-point projective types (24,427 marking orbits). This directory constructs explicit integer homogeneous coordinates and audits the remaining canonical keys.

Each sorted input record comprises 15 bytes of canonical determinant sign bits, followed by a byte giving the number of marking orbits (1 to 10). The 120 triples are in colex order and each byte's bits run most significant first. Triple (0,1,2) has sign zero; all subsequent bits represent positive or negative determinants. The source replay establishes the canonical key and the marking-orbit multiplicity. The independent partition test checks that eligible and forbidden records are a disjoint, complete subdivision with those same multiplicities.

## Construction

Send the unique collinear triple to the line at infinity. Try each of the six permutations p,q,r of its three points. Set p=(1,0,0), q=(0,1,0); the remaining horizon direction r=(u,v,0) has known u in {−1,1} and known sign of v. Reorient each of the seven finite columns so that its last coordinate is 1, recording the signs to restore the requested chirotope. The contractions at the three horizon points specify strict x order, y order and an order of the diagonal projections.

Fix increasing integer abscissae, starting with equally spaced values. For later attempts draw six positive integer gaps using a seeded xorshift stream. After 16,000 gap choices, switch to a mixture of uniform grids, higher-resolution lognormal draws and geometric integer scales. Only two eligible keys required this last change of scale. For these fixed x values the signed determinant inequalities of the finite triples are linear in the ordinates. Translate the smallest y to zero and use six positive consecutive gaps in sorted y order. Add one positive variable for the magnitude of v. The resulting 48 homogeneous strict inequalities comprise six gap lower bounds, six consecutive diagonal-order constraints, 35 finite triple signs and the slope magnitude lower bound. Scaling a feasible vector establishes equivalence with requiring every margin to be at least one.

The C# implementation searches this seven-variable system with a phase-I simplex tableau. It scales and rounds a numerical candidate to integers, reverses the temporary column signs, and checks all 120 determinant signs, with arbitrary-precision fallback on overflow. A candidate that fails any determinant check is discarded. The construction certifies successful realizations; a failed gap search alone conveys no nonrealizability verdict.

## Reproduction and independent check

Python 3.10+ and a C# compiler with System.Numerics suffice. Supply the three catalogue outputs generated from sign data and the independently certified obstruction list. No coordinate catalogue or floating-point optimizer package is needed.

    python replay.py --abstract INPUT/all-abstract.bin --eligible INPUT/all-eligible.bin --forbidden INPUT/all-forbidden.bin --cache CACHE --csc csc

On Linux with Mono use --csc mcs --runner mono. The replay verifies SHA-256 for each complete canonical input and compares every record with its corresponding partition member. It compiles the solver, constructs a separate explicit integer witness for every eligible record, and invokes an independent Python-integer checker. The checker forms exact pair-line coefficients, evaluates the other point by a dot product and compares the packed result with the original 15-byte canonical key; it separately verifies that the unique zero is at the designated first triple.

The witness stream is checkpointed every 8,192 records. On success a byte value of 1 precedes the 30 signed integer coordinates in column order. Each integer uses zigzag then unsigned LEB128. A zero status explicitly identifies an unresolved request. Each block's receipt stores the SHA-256 of its full canonical input slice and marking totals. The Python checker validates the raw receipts, byte boundaries, complete determinant comparisons, unresolved lists and sorted record order. To audit previously constructed integer data without rerunning the geometric search:

    python verify_binary.py INPUT/all-eligible.bin CACHE/coordinates --output CACHE/independent-audit.json

Floating-point search affects which integer coordinates are found; the exact arbitrary-precision checker alone is enough to confirm the determinant evidence for a stored stream. The phase-I implementation, integer lift and replay tools were produced by OpenAI GPT-6.2 Astra.
The reference replay produced 298 coordinate chunks totaling 93,699,740 bytes. Their concatenated SHA-256 is 593ce609fdaf9832c6c7da6827279e3d01e7e3be4b560fa7b37361bc7d00344b. The constructor used 134.719 CPU seconds (156.410 seconds elapsed), and the independent checker read every witness in 152.288 seconds on the recorded host. An earlier independent cover using a separate two-record completion reached the identical mathematical result.
