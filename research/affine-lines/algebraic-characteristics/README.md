# Positive characteristics of 122 algebraic ten-point matroids

This table covers the 45 real, rationally nonrepresentable incidence types and the 77 complex-representable unorientable types from the ten-point simple rank-three catalogue. The ground field for a positive characteristic p is the **algebraic closure** of the prime field. The key-wise list of excluded characteristics is `excluded-primes.json`.

| Excluded primes | Types |
|---|---:|
| None | 55 |
| 2 | 29 |
| 3 | 18 |
| 2 and 3 | 11 |
| 2 and 5 | 9 |

Thus 73 types are representable in characteristic two, 93 in characteristic three, 113 in characteristic five, and all 122 in every characteristic at least seven. Among the 45 real types, 17 fail in characteristic two and five fail in characteristic five. Among the 77 unorientable types, 32 fail at two, 29 at three and four at five.

## Replay

Run `python replay.py` using Python 3.9 or later. To check the incidence keys and original matrix label orders, run `python check_sources.py r03n10.txt.xz` with the original compressed Matsumoto catalogue. The optional arguments `--join matroid-join.json --complex complex.json` check the 45- and 77-type input sectors. The catalogue SHA-256 is `5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49`. [Matsumoto, Moriyama, Imai and Bremner's enumeration](https://doi.org/10.1007/s00454-011-9388-y) · [Catalogue distribution](https://github.com/gmou3/matroid-database)

In each key, the bits enumerate lexicographically ordered triples among labels 0,…,9 from least to most significant. A set bit prescribes collinearity. The other triples must have nonzero determinants.

## All primes outside a finite list

Each entry of `models.json` gives a primitive integral polynomial f(t) and ten homogeneous columns of integer polynomials. Ascending coefficient lists represent univariate polynomials. The checker verifies that each prescribed zero determinant is an integral multiple of f. For each basis determinant b, it computes the nonzero integer resultant Res(f,b) by fraction-free elimination of the Sylvester matrix. It checks that every prime divisor of these resultants and of the leading coefficient of f belongs to the entry's finite list.

For every prime outside that list, the reduction of f has positive degree and each basis determinant is coprime to it. Any root in the algebraic closure yields a representation there. The 463 listed pairs of a type and a prime are candidates for further checking.

## The exceptional pairs

For 376 pairs, `modular-models.json` provides homogeneous polynomial columns and a positive-degree modulus over a finite extension E of the prime field. The checker verifies that every prescribed zero determinant vanishes modulo the modulus, and that every basis determinant is coprime to it. Thus every root of the modulus in the algebraic closure supplies a realization. Extension coefficients are encoded in base p in ascending powers of a root of the specified finite-field polynomial. The checker verifies inverses for all nonzero elements of every non-prime coefficient field used.

For 87 pairs, `modular-obstructions.json` gives a universal projective-frame chart in the specified characteristic. The frame maps to the coordinate vectors and (1,1,1). A free point is in the chart (1,s,t) because the corresponding basis is required nonzero. A point on the secant AB is A+sB up to projective scaling, since it is distinct from B. Two distinct secants intersect in their unique cross product. The checker verifies these premises from the incidence pattern. Uncanceled cross products describe every putative realization over any field of that characteristic.

The checker verifies polynomial identities in the prime field. These force a basis determinant to vanish, turn a prescribed incidence determinant into a product of forced-nonzero factors, or give a Bézout identity for simultaneous vanishing requirements. These contradictions survive extension of the field. Taking the checked complement of the 376 coordinate certificates gives the 87 excluded pairs.

## Ten characteristic-zero cubic minima

The separate command `python check_cubics.py` verifies that every characteristic-zero realization of each of the ten unsigned patterns in `cubic-lower.json` contains a cubic field. A universal projective chart forces a univariate cubic to vanish after removing factors that divide required bases. The checker verifies every factorization and tests all possible rational roots. Since the earlier signed classification has a real cubic realization for each of these patterns, their minimum number-field degree remains three even if complex realizations are allowed. The cubic proof and the positive-characteristic table use separate certificates.
