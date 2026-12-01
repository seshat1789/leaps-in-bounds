# All ten-point configurations of incidence weight at least twelve

From a writable dense-fields directory, after running the small-flat abstract census and the long-flat extraction:

    python unrestricted/prepare.py POSITIVE-PARENTS.txt NEGATIVE-PARENTS.txt
    python unrestricted/run.py
    node unrestricted/join.cjs abstract/classes.jsonl LONG-SELECTED.jsonl

The last command checks the exact set partition and writes unrestricted/result.json. Compare with unrestricted/reference.json. The normalized catalogue digest uses the same fixed-width signed canonical key and statistics as abstract/check.py.

The minimum-rich-line-degree deletion proof also applies when larger flats are allowed. A rank-dropping deletion would leave nine collinear points, but the corresponding near-pencil has weight seven. Each selected old line gains one weight unit when enlarged by the new point, regardless of its previous size. Distinct selected old lines must use disjoint labels. The unrestricted preparation therefore allows every old flat as a support and imposes no upper size bound on the parent. Degree changes among old labels still arise only for a newly enlarged ordinary pair.

All 461,053 signed parent classes were screened. The same 79 parents are eligible; 564 of 28,000 enumerated oriented suffixes pass the dense minimum-degree criteria. They give 123 projective classes, 1,052 label markings and 3,265 affine chamber orbits. The complete signed key set is exactly the disjoint union of the previous 118 and the five signed long-flat records. The field attribution of those five is supplied by the separate long-flat classification and checked here by signed key. Of the additional types two are rational, one is quadratic and two are nonreal.
