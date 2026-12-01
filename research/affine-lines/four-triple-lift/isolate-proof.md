# Splitting the higher-line histories by isolated labels

A label is called isolated here when it lies on no dependent triple of the old configuration. The number of isolates and whether the horizon is isolated are invariants of an affine type. Taking different constructive bounds in different such buckets is valid because the buckets are disjoint.

## Nonface placements on a generic realization

Use the generic perturbation lemma of the preceding lift. Every secant through an isolated point has two labeled endpoints and is movable. Every external vertex incident with such a secant is ordinary, since its old isolated endpoint is free to move. A new point in an open edge makes each old isolated endpoint on that secant nonisolated. An external vertex makes the old isolated labels on its incident secants nonisolated. The distinguished new point is itself nonisolated in either case.

Let a projective parent have n points including h isolates, L secants, Q old point–secant incidences and b=n−h nonisolates. Set d=n−1, l1=hb, l2=choose(h,2), l0=L−l1−l2 and Q0=Q−2(l1+l2). The three line classes contain zero, one or two old isolates. For each *specified subset* of t isolated labels, the numbers of edge and vertex placements having exactly that subset of isolates on their incident secants are:

| t | Edges | External vertices |
|--:|--:|--:|
| 1 | b(L+3−d)−(Q−hd) | b l0−Q0 |
| 2 | L+3−2d | l0+b(b−1) |
| 3 | 0 | 3b |
| 4 | 0 | 3 |

An ordinary secant with endpoints of pencil degrees d1,d2 through an isolate has L+3−d1−d2 open edges. For vertices, count the unordered pairs of disjoint secants with the specified isolate set. For t=2 they are an isolate-pair secant meeting an isolate-free secant or two one-isolate secants meeting at distinct nonisolated endpoints in their old supports. For t=3 choose the isolate packaged with the nonisolated endpoint. For t=4 partition the four isolates into two unordered pairs. All intersections counted are ordinary, hence no duplicates. For t=0 subtract the exact positive-t contributions from the old independent lower bound on total edges and external vertices. This yields a lower bound for each of those two remaining counts.

## Ordered placements

For an old h-isolate parent, use F open faces. For an isolate subset A write P(A) for the nonface count just derived and V(A) for its vertex part. A face placement creates one isolate. A nonface placement creates none and decreases the old count by |A|. For two ordered placements, two faces give F² histories. Face and nonface in either order give FP(A). Two nonfaces with subsets A and B give P(A)P(B)−1_{A=B}V(A); a zero-dimensional vertex cannot host two distinct points. Counts at t=0 can be regarded as a selected subset of the available vertices and edges, so this subtraction remains valid for lower bounds. The endpoint remains isolated if the last placement is a face. Two nonfaces leave h−|A∪B| isolates; one face and one nonface leave h+1−|A|.

All old nonzero brackets remain under sufficiently small perturbations. Choose free face and edge points generically after fixing the old type. For two exterior vertices any further old isolate outside both supports can move independently of their defining secants; hence it can avoid their connecting line. Only finitely many determinant equalities occur across these possibilities. This justifies preserving each isolate outside the stated affected sets for a single generic realization. If positions lie on the same secant, its isolated endpoints are already in the support sets. In the numerical control every such avoiding condition was checked explicitly for the possible pairs of two external vertices.

The direct formula in isolate_counts.py groups A,B by |A|, |B| and |A∩B|; their ordered multiplicity is choose(h,|A|) choose(|A|,|A∩B|) choose(h−|A|,|B|−|A∩B|). It sums back to the original (F+E+V)²−V direct histories. audit_isolate.py instead enumerates the actual isolate bitmasks, pairs all supports, and accumulates rational mass in a common integer unit.

## Summing and re-marking

For each weighted eleven-label parent bucket H, a lower bound m for its projective reciprocal group mass and p admissible histories of a specified role give at least ceil(mp) distinct history types. Different H are distinguishable before auxiliary labels are forgotten. For one extension the last point is the horizon, and its membership in the isolate class is recorded. Re-marking a daughter from a face uses the previous daughter's mass lower mf/(h+1) and the separate cardinalities of the two horizon classes.

For two new points the last point is the horizon and the first is auxiliary. In a bucket with s final isolates and horizon status z∈{0,1}, there are s−z possible isolated auxiliary labels and 12−(s−z) nonisolated auxiliary labels. Divide history counts separately by the corresponding positive cap, or combine and divide by 12, and take the largest lower bound. If a role is impossible, it contributes zero. The alternative construction first adjoins an isolate by a face, using mass mf/(h+1); the new parent has 12 points, h+1 isolates, L+11 secants and Q+22 incidences. Its face, edge and vertex lower bounds are f+21+D, e+22+2D and v+D with D=11L−Q. Split its placements using the same support formulas. Re-marking after two face extensions gives a third lower bound per bucket, by multiplying its projective mass by the number of labels of each horizon class.

A weighted history total for a final isolate class divided by the product of allowable label-role multiplicities is also a lower bound on the unmarked projective mass of that class by orbit–stabilizer. For two ordered marks of the same role the second multiplicity is one smaller. This calculation uses the unrounded weighted histories. Multiplying the resulting mass lower bound by the requested horizon multiplicity and taking its ceiling can strengthen the direct marked bounds. Within each final bucket take the largest of the valid whole constructions. The all-isolated (uniform) bucket is omitted and its independent general-position lower bound added separately, together with the rank-two all-parallel type.
