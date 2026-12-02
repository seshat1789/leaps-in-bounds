# Ten-point configurations with incidence weight ten or eleven

For a simple spanning projective rank-three oriented matroid, let its incidence weight be the sum of m−2 over all maximal lines containing m≥3 points. Mirror images and projective reorientations are identified. A label marking chooses one of the ten points. An affine order type chooses a chamber of the dual projective arrangement. Both choices are counted up to the signed projective automorphism group. These are abstract counts; realizability and field restrictions require their own certificates.

| Weight | Signed projective classes | Unsigned incidence shapes | Label markings | Affine chamber orbits | Reciprocal group mass |
|---:|---:|---:|---:|---:|---:|
| 10 | 45,106 | 1,212 | 448,958 | 1,570,133 | 134,443/3 |
| 11 | 3,212 | 543 | 31,596 | 106,154 | 3,135 |

## Replay

Place this directory at research/affine-lines/incidence-weight-census, alongside forbidden-deletions, ten-point-order-types and remarking. The five reused source files are pinned by normalized LF SHA-256 in dependencies.json. The script accepts Python 3.10+, Node.js and a C# compiler (Mono mcs on Linux, Windows csc). Use separate writable output directories for the two weights. The parent cache is the output of the public order-type-identity replay from the original FMM archives and contains positive-parents.txt, negative-parents.txt and both signed action files. The preliminary parent selection verifies normalized catalogue checksums. The optional obstruction input is the LF-normalized signed-word stream exported by ten-point-specializations.

    python replay.py --weight 10 --parents PARENT_CACHE --output OUT10 --historical NONREAL_WORDS --csc mcs --runner mono
    python replay.py --weight 11 --parents PARENT_CACHE --output OUT11 --historical NONREAL_WORDS --csc mcs --runner mono

On Windows use --csc with a C# compiler path and omit --runner. Every signed class is written to classes.jsonl, with its representative chirotope, full signed canonical key, automorphism order, label-orbit count, chamber count and chamber-orbit count. The output also includes shapes.txt, shape-map.jsonl, control.txt, and the optional exact historical signed-key join. expected.json pins the complete signed catalogue of each sector. Its LF records contain the key, group order, label markings, chamber count and chamber orbits in lexicographic key order.

## Enumeration and independent checks

Deleting any label leaves rank three because the only exception is a nine-point line plus one exterior point, which has weight seven. Choose a deleted label of minimum degree among multiple lines. A new point on d multiple lines enlarges d distinct old supporting lines, each a full ordinary pair or a pre-existing multiple line. Their old label sets are disjoint, hence d≤4. Weight increases by exactly d. An old point's multiple-line degree increases precisely when one of the selected ordinary pairs contains it. The selection tests all possibilities and keeps ties for the minimum. The signed contraction extension census from forbidden-deletions then enumerates all simple extensions of the resulting parents and checks all ten signed contractions and the rank-three support. The signed pencil canonicalizer removes duplicates and counts both kinds of orbits.

AllDeletions.cs independently traverses contraction-row domains for every possible deleted label. In the contraction at an old pivot let z be the number of other old points collinear with the new label and the pivot. Charge a pivot with z>0 the fraction 1/(1+z); charge zero otherwise. The total is the number of rich lines through the new point. This gives an independent weight test using integer arithmetic at scale 2520. Sum each parent's passing extensions weighted by its reciprocal signed group order. Orbit-stabilizer gives exactly ten times the child's reciprocal projective group order when all deleted labels are counted. The disconnected parent is a near-pencil of weight six: at most two disjoint supports can be chosen, since each ordinary pair uses the one exterior point and the eight-point line meets every such pair. It cannot reach weight ten. No group correction is thus required. The signed mass of both primary catalogues agrees exactly with the independent all-deletions pass; expected.json gives the positive/negative split.

Finally the independent ten-point-order-types frame and signed-circuit checker verifies every representative's signed rank-three axioms, automorphism group order, number of chambers, and number of inequivalent acyclic orientations. The complete historical stream matches 3,382 weight-ten and 493 weight-eleven projective types. Only a separate geometric proof can classify any of the remaining entries.

The nine-point projective classification and realizability data are due to Fukuda, Miyata and Moriyama. This enumeration and audit were prepared with OpenAI Codex (GPT-6.2 Astra). [Source classification](https://arxiv.org/abs/1204.0645)
