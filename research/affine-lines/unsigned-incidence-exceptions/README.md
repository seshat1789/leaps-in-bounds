# Incidence certificates for the last 107 unsigned ten-point types

These certificates settle 107 simple rank-three incidence patterns left undecided in the unsigned catalogue join. Of these, 106 have no realization over any characteristic-zero field. The nine-collinear near-pencil has an integer realization.

Run `python replay.py` using Python 3.9 or later. To check that the certificate keys exhaust the original undecided entries, add `--catalogue /path/to/matroid-join.json`. The replay uses exact polynomial arithmetic implemented with the Python standard library. The bit numbered `i` in a shape key records collinearity of the `i`th lexicographically ordered triple of labels 0 through 9, with bit zero least significant. Missing triples must have nonzero determinants.

## Why the charts cover every realization

Four labels with all four determinants nonzero form a projective frame. A projective transformation and column scalings take them to the three coordinate points and (1,1,1) over the realization field. Each subsequent construction step places one previously unused label.

* A free point is written (1,s,t). The checker verifies that the target incidence data require a nonzero first coordinate.
* A point on a secant through old columns A,B is written A+tB. Every point on this projective line other than the already occupied point B has this form up to column scaling.
* A point on two distinct secants is their unique intersection. The checker verifies that the intended incidences contain each old pair and the new point, and that at least one triple among the old endpoints is noncollinear. It constructs the intersection with two line cross products followed by their cross product.

Induction shows that every realization has parameter values for which these polynomial columns represent its points. The verification retains the raw cross products without canceling a factor or dividing by a variable. Thus each identity applies at every parameter specialization that could realize the incidence data.

## Contradictions

For 95 patterns a determinant required to be nonzero is identically zero in the universal chart. For the other 11 a determinant required to vanish equals a nonzero rational constant times a product of polynomial factors. Each listed factor divides a determinant required to be nonzero. The checker verifies polynomial multiplication and divisibility independently over the rationals. A unit with an empty product is also allowed. These identities preclude every realization in characteristic zero.

The remaining key is `fffffffffffffffffffff000000000`. The ten columns are (0,0,1) and (1,i,0) for i=1,…,9. The checker verifies its complete zero pattern over the integers.

The frame search and discovery factorization used SymPy. Neither discovery step is a prerequisite for the certificate replay. The certificate set addresses the 107 keys in the initial join. Earlier rational, irrational and unorientable decisions remain the corresponding source catalogue's inputs.
