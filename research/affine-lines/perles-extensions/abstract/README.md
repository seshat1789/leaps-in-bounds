# Extensions of the nine-point Perles configuration

The fixed signed parent is row 456115 (zero-based) of the positive FMM nine-element rank-three catalog. One additional simple point gives 220 possible labeled signed suffixes, up to antipodal reversal. The unmarked signed projective quotient has 118 types, 1,112 element-marking orbits and 3,726 chamber orbits.

Run from this directory, supplying the earlier 420,713 signed nonreal exclusions and the geometric enumerator's exact witness output.

    python replay.py nonreal-words.txt --witnesses ../geometry/witnesses.jsonl --csc csc

Dependencies are Python 3, Node.js and a C# compiler. Mono users may specify --csc mcs --runner mono. The replay writes its derived streams in this directory. The raw suffix enumerator exhausts the ray and sector choices in each old rank-two contraction and enforces agreement of each old pair. It excludes nonsimple extension positions and chooses one sign of the new homogeneous column. The separate FMM nine-parent census gives the same row control, 220 labeled extensions and 118 orbits of the parent automorphism group. Here the unmarked projective count independently equals 118.

A pencil-based canonicalizer and a separate four-column signed-frame canonicalizer agree on the entire partition of the 220 words and every marking multiplicity. For all 118 representatives the C# audit tests the rank-three signed axioms, eliminates signed circuits to recover the projective chambers, determines the full reorientation group from frame images, and counts chamber orbits. The historical comparison filters on incidence invariants and then matches full signed projective keys.

The 206 witnessed suffixes represent 111 types. Each restricts to the irrational Perles configuration, so all 1,042 corresponding marking orbits and all 3,496 chamber orbits require irrational coordinates. The other 14 suffixes give seven nonreal types, all present among the previous 420,713 exclusions. Their 70 marking orbits and 230 chamber orbits are already included in that exclusion total.
