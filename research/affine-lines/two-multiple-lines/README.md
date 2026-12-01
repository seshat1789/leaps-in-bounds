# Ten projective points with at most two multiple lines

A multiple line contains at least three of the ten distinct points. For simple rank-three projective types with at most two such lines, **12,461,538 projective types are realizable and 15,396 are nonrealizable**. Every realizable type admits rational coordinates. Distinguishing any of the ten points as the affine horizon gives **124,560,925 real and 153,562 nonrealizable affine markings**. In the dual projective arrangement of ten lines, at most two intersection points have multiplicity at least three. The projective completion has rank three throughout.

The 29 rows of [reference.json](reference.json) separate the two line sizes and whether the lines meet at a labelled point. A zero size denotes an absent multiple line. The one marking of the near-pencil in which deleting the horizon drops the rank is included. The separate rank-two all-parallel arrangement lies outside the census.

## Reproduce the totals

Supply the nine-point signed parent-and-action cache from [abstract-census](../abstract-census) and the hashed ten-point class stream generated using the `--classes` option in [long-flat](../long-flat). Keep sibling research folders together. The replay uses Python 3 and a C# compiler.

    python replay.py --catalogue CATALOGUE --long-classes sorted-classes.txt --cache OUTPUT --csc csc

On Linux with Mono use `--csc mcs --runner mono`. The output checks every size and incidence row against an independent count of abstract affine markings.

## Why these cases exhaust the family

With a line of size five or more, recover each maximal line directly from the zero determinants of the complete verified [long-flat classification](../long-flat). When the largest line has size at most four, the only nonsimple intersections are single lines of size three or four, or pairs with sizes (3,3), (4,3) and (4,4). The projective uniform counts are in Tables 1 and 2 of [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645). The uniform marked counts come from the [abstract census](../abstract-census) and the [real general-position count](https://github.com/daniel-munro/leaps-in-bounds/blob/main/notes/affine-line-arrangements-general-position.md). The remaining small-line strata use their independently checked signed realizability classifications. [One triple](../one-triple) · [One four-point line](../four-collinear) · [Two disjoint triples](../two-disjoint) · [Two intersecting triples](../centered-triples) · [One four- and one three-point line](../four-three) · [Two four-point lines](../double-four)

For an independent check, delete the marked point and enumerate all compatible signed one-point extensions of each original nine-point parent with at most two multiple lines. A new point either enlarges an old multiple line or creates a new one through a pair of old labels. The counter keeps their label sets, counts any meeting label, and applies Burnside's lemma to the signed parent automorphisms. Summing over the catalogue and restoring the single rank-dropping near-pencil marking reproduces all 29 abstract row totals.

Rational realizability also follows directly from the incidence pattern. Choose homogeneous coordinates in which the at most two multiple lines are rational coordinate lines. Keep their mutual intersection fixed if it is labelled. Approximate the other points on each line by rational points on that same line, and approximate all unconstrained points by rational points in their coordinate charts. The finitely many nonzero bracket signs persist throughout a sufficiently small neighborhood. This explains why none of the necessarily irrational types from the general ten-point catalogue can occur here.

OpenAI Codex with GPT-6.2 Astra researchers prepared the calculations and their independent checks.
