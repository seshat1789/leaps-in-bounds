# Integer witnesses for four collinear triples

The solver accepts one incidence shape per file. The 10 hexadecimal digits of the shape ID give a four-bit mask per label indicating which of four three-point lines contain it. Each 17-byte record stores the 120 positive sign bits in colex order, most significant bit first, followed by its number of marking orbits and projective stabilizer order. The zero brackets are the triples whose three masks have a common bit. All other unset bits encode negative brackets.

Run the source-only replay against the completed public canonical four-triple census. Supply the output directory containing its positive and negative parent chunks and its seeds directory. Provide a separate writable cache directory with room for the selected streams and coordinates. The original dedicated cache layout with batches, negative and seeds directories is also supported.

    python replay.py ../four-triple-census/cold-output results --csc csc

The public census retains the original positive-parent order within each shape. The adapter concatenates its numbered positive chunks, removes complete 17-byte records occurring in a seed or a negative-parent chunk, and partitions the retained stream using the reference input counts. The first pass's accepted and unresolved counts sum to its input count. Each historical batch must match its original source SHA-256, and the shape stream must end at the last batch boundary. The 109 historical batch/shape digests were reproduced from the completed public census output. A normal-entry replay of batch `139264/00003569ac` also matched both witness passes, with 497 checked rational classes and 4,946 markings.

    python replay.py ../four-triple-census/cold-output results --verify-sources-only
    python replay.py ../four-triple-census/cold-output results --batch 139264/00003569ac --csc csc

On Linux with Mono use --csc mcs --runner mono. Keep Python assertions enabled. Add --python-audit to check the arithmetic with Python integers instead of using the faster independent C# checker. Both check every one of the 120 determinants for every reported projective class. Check.cs uses a separate six-term determinant, checked 64-bit arithmetic, and arbitrary precision on overflow. Python uses unbounded integer arithmetic throughout.

The replay rebuilds the C# solver and independent verifier from the included sources, removes all certified exclusions, and compares each complete selected stream to its SHA-256. It reconstructs the explicit integer coordinates with the search mode and round counts recorded in reference.json. For each pass it verifies accepted-key, unresolved-key and coordinate SHA-256, reconciles marking counts, and requires every class in the final complement to have a checked witness. Each output stores a status byte per record and, for each successful record, 30 signed integer homogeneous coordinates stored with zigzag variable-length integers.

## Why this search can certify a witness

Choose two axis points whose joining line has no third label. A projective transformation takes them to the horizontal and vertical points at infinity. Normalize each remaining homogeneous representative to affine height one using its signed bracket with the two axes. The two contractions specify the weak orders of the eight abscissae and ordinates, including equalities. The expanded solver tests all axis pairs that cover at least three of the four incidence lines. Such a pair exists for every one of the fourteen possible shapes. Early batches also used searches restricted to axes of maximum coverage, with an ordering convention identified in their receipts. It suffices to test positive integer gaps between distinct abscissae because the goal is to exhibit rational witnesses.

With abscissae fixed, ordinates are partial sums of positive gaps. Signed determinants of finite triples are homogeneous linear forms in those gaps. An uncovered incidence gives one homogeneous equality. Eliminate a gap whose coefficient has largest absolute value, including its positivity constraint, and solve the remaining strict inequalities by phase-I linear programming after rescaling their right-hand sides to one. For a candidate solution, round the other gaps and multiply them by the absolute pivot coefficient. Restore the eliminated gap exactly from the equality, then perform a signed integer determinant check. The Python checker recomputes all 120 determinant signs for every accepted record.

Search failure is recorded as unresolved. A real census additionally needs a complete list of abstract types, sound obstructions for the excluded subset, and a verified witness for every other type.

## Verified totals

The full audited complement contains **20,328,706 rational projective types and 203,255,819 rational markings**. The independent integer checkers collectively recomputed **2,439,444,720 signed determinants** for successful records. All fourteen incidence shapes have empty unresolved streams.

| Four-line incidence ID | Rational projective | Rational markings | Certified nonreal projective | Certified nonreal markings |
|---|---:|---:|---:|---:|
| 00003569ac | 72,092 | 720,319 | 215 | 2,071 |
| 00012479ac | 1,138,899 | 11,388,900 | 3,641 | 36,398 |
| 00012569ac | 1,461,532 | 14,610,232 | 6,060 | 60,588 |
| 00112468ad | 4,469,392 | 44,693,176 | 18,447 | 184,454 |
| 00112469ac | 3,831,367 | 38,313,670 | 9,056 | 90,560 |
| 00123458ac | 1,908,106 | 19,071,528 | 6,841 | 68,321 |
| 01112468ac | 742,161 | 7,421,532 | 1,271 | 12,698 |
| 011224488f | 113,814 | 1,136,168 | 571 | 5,706 |
| 011224489e | 1,946,923 | 19,469,230 | 5,015 | 50,150 |
| 01122449ac | 552,562 | 5,525,512 | 2,984 | 29,798 |
| 01122458ac | 3,331,843 | 33,309,510 | 7,485 | 74,770 |
| 111224488e | 94,424 | 943,410 | 312 | 3,054 |
| 11122448ac | 483,471 | 4,834,130 | 1,253 | 12,526 |
| 112234488c | 182,120 | 1,818,502 | 171 | 1,706 |
