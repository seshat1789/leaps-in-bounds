# Abstract dense signed sector

The inputs are the normalized rank-three positive and dualized negative FMM catalogues from the order-type identity replay, together containing 461,053 projective nine-point classes. Distinct simple points and spanning rank three are assumed. For ten points with no five collinear, every deletion remains spanning. Choose a deleted label of minimum degree among the multiple lines. The incident multiple lines leave disjoint ordinary pairs or three-point lines after deletion. If there are d such lines, the child's incidence weight exceeds the parent's by d. Among old points only endpoints of selected ordinary pairs gain degree, each at most one. These give the filtering conditions in prepare.py. Retaining every tied minimum guarantees completeness; canonicalization of signed children removes repeats. The parent catalogue covers negative as well as positive projective classes, and arbitrary reorientation and relabeling of a parent transport its extensions bijectively.

Run prepare.py with positive-parents.txt and negative-parents.txt, then node census.cjs. The generator enumerates oriented contractions at all old pivots and checks the support and signed rank-three axioms at all ten. The signed pencil canonicalizer enumerates projective classes, label orbits and projective chamber orbits. The 77 positive and two negative candidate parents admit 28,000 enumerated suffixes, of which 555 pass the shape and pivot criteria. These give 118 projective classes, 1,014 label markings and 3,154 affine chart orbits.

Run node join.cjs nonreal-words.txt all-real.jsonl to reproduce joins.json. The join uses a label-invariant multiset of incident line sizes per label for prefiltering, followed by full signed canonical keys. It checks the label marks reported by the historical obstruction catalogue. The solver supplies 91 distinct witnessed real classes and the historical exclusions supply all 27 remaining classes, with no overlap. The signed census was implemented using OpenAI Codex with the FMM source classification and sibling pencil, extension and geometric solvers.

## Portable replay

Use a writable copy of the complete research package with dense-fields, forbidden-deletions, remarking and ten-point-order-types as siblings. From dense-fields, run Python 3.10+ and Node.js:

    python inputs/screen.py POSITIVE-PARENTS.txt UPDATED-MASSES.tsv
    python inputs/every.py POSITIVE-PARENTS.txt
    python abstract/prepare.py POSITIVE-PARENTS.txt NEGATIVE-PARENTS.txt
    node abstract/census.cjs
    node abstract/join.cjs NONREAL-WORDS.txt ALL-REAL.jsonl
    python abstract/check.py

The positive and negative files come from the parent preparation step in the order-type identity replay. The code checks the normalized rank-three hashes. Use the complete final 4,905-row incidence-mass table, the 420,713-row signed exclusion stream from the ten-point specialization replay, and the dense field solver's all-real.jsonl. The first two commands produce the inputs for the dense solver. The signed enumeration can run independently. Generation writes intermediate files alongside the scripts.

The final check compares SHA-256 over sorted ASCII lines containing the full signed canonical key, projective group order, label markings, projective chamber count and affine chart orbits, delimited by a space and terminated with LF. It checks all 118 classes and each disjoint subset against reference.json. The 91 geometric keys and 27 independently obstructed keys exhaust the abstract signed census, so every class has a field-independent real/nonreal decision.
