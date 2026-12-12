# Contact counts and congruence for the fixed t22a frame

Count both disk–disk and disk–wall tangencies, as in [contacts.md](contacts.md).
The twenty frame sites contribute 47. Identify the right cage with the left
cage $K$ by reflection in the triangle's vertical median. Then each
placement of two indistinguishable additional disks has coordinates
$(p,q) ∈ K²$: $p$ is the left position and $q$ is the reflection of
the right position. Up to congruence, the parameter is the unordered pair
{ $p$, $q$ }, with repetitions allowed. A placement has reflection symmetry
exactly when $p=q$.

Indeed, all three board vertices are occupied, so even if only the centers
are specified, their convex hull recovers the board. The base has four
centers and each sloping side has six. Neither loose site can reach a wall.
Any congruence must therefore preserve the base, leaving only the identity
and the median reflection. The latter preserves the frame and exchanges
the two parameters. This also rules out extra congruences when a loose disk
touches several frame disks.

## Exact-contact strata

The [cage description](cages.md) partitions the connected cage into
seven path-connected strata according to their exact contacts.
The three arcs exclude their endpoints.

| Left-cage piece | Added contacts | Frame sites touched |
|---|---:|---|
| Interior | 0 | none |
| Arc (PT) | 1 | 14 |
| Arc (TV) | 1 | 16 |
| Arc (VP) | 1 | 9 |
| Vertex (V) | 2 | 9, 16 |
| Vertex (P) | 3 | 2, 9, 14 |
| Vertex (T) | 4 | 14, 16, 18, 19 |

The two counts add because the opposite cages are separated by more than one, so
there is no loose–loose contact. At each total, the connected components
of the congruence quotient are indexed by **unordered pairs of cage pieces**
whose weights sum to the total minus 47.

| Total contacts | 47 | 48 | 49 | 50 | 51 | 52 | 53 | 54 | 55 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Components up to congruence | 1 | 3 | 7 | 4 | 5 | 4 | 2 | 1 | 1 |
| Components containing symmetric placements | 1 | 0 | 3 | 0 | 1 | 0 | 1 | 0 | 1 |

To see why components cannot meet at fixed total, each inactive tangency
has strictly positive clearance at a given placement and stays inactive
nearby. Preserving the total then preserves every active tangency. Thus
the pair of pieces is locally constant, up to exchange in the quotient.
For distinct pieces $A,B$, their component is homeomorphic to their product.
For a repeated piece $A$, it is the quotient of $A^2$ by exchange and
its symmetric placements form the diagonal. These components are all
path-connected. For a repeated open arc, exchanging the order of its two
coordinates identifies the two possible strict orderings. For the repeated
interior, the interior is an open disk (rescale each nondegenerate vertical
section onto an open interval), so two distinct points can move past each
other. Hence the asymmetric part of each component, when nonempty, is
also path-connected. A repeated vertex gives a single symmetric placement.

For **50 contacts**, exactly four components occur: an interior position
paired with (P), or (V) paired with a position on one of the three
open arcs. There is one two-dimensional family and three one-dimensional
families. None is symmetric. Two such placements are congruent precisely
when their continuous position agrees after identifying the cages by
reflection and their vertex agrees. In particular, different positions
within one open arc already give incongruent 50-contact placements.
These counts concern this fixed frame and do not classify other 22-disk
arrangements with the same bond count.
