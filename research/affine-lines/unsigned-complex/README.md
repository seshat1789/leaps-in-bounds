# The 201 unorientable simple rank-three matroids on ten elements

Exactly **77** of the 201 patterns in the unorientable Matsumoto catalogue admit a complex representation. For each of these 77 the following field is both necessary and sufficient in characteristic zero. The other **124** have no representation over any characteristic-zero field.

| Required subfield | Incidence types |
|---|---:|
| Q(√−3) | 55 |
| Q(i) | 20 |
| Q(√−7) | 1 |
| Q(ζ₅) | 1 |

A characteristic-zero field K realizes a listed pattern exactly when it contains a copy of the indicated field. In the last row the certificate uses a root of Φ₁₀(t)=t⁴−t³+t²−t+1. A primitive tenth root generates the same field as a primitive fifth root.

## Replay

Run `python replay.py` with Python 3.9 or later. No third-party libraries are required. The optional `--catalogue matroid-join.json` verifies that the keys equal the unorientable sector in the earlier unsigned join. To check the incidence keys and labels directly against the two original source files, run `python check_sources.py r03n10.txt.xz unorientable.txt`. The latter argument is the uncompressed ten-element rank-three unorientable record list from the source distribution. The script verifies both input digests before checking all 201 explicit relabelings. [Matsumoto, Moriyama, Imai and Bremner's enumeration](https://doi.org/10.1007/s00454-011-9388-y) · [Catalogue distribution](https://github.com/gmou3/matroid-database)

In every certificate the least significant bit corresponds to the first of the 120 lexicographically ordered triples of labels 0,…,9. A set bit prescribes a collinearity. All other triples are bases. Source rows use colexicographic order, which `check_sources.py` converts explicitly.

## Existence and field necessity

In `complex.json` each homogeneous coordinate is a polynomial in a root t of the supplied defining polynomial, with rational coefficients in ascending order. The verifier computes every determinant. A prescribed zero is divisible by the defining polynomial. A basis determinant is coprime to it. Thus the model works at every complex root. The quadratic discriminants agree with the specified square classes. The quartic is Φ₁₀.

The polynomial charts underlying `field-conditions.json` normalize a projective frame to the three coordinate points and (1,1,1). A free point is (1,s,t), with its first coordinate forced nonzero by a basis. A point on a secant AB is A+sB up to column scaling, because B is a separate old point. Two distinct secants intersect in their unique cross product. The checker verifies the needed basis and incidence conditions at every step. These constructions describe every possible realization over the field of definition. No parameter-dependent denominator is canceled.

Each field certificate factors an incidence determinant into h raised to a positive power, a nonzero constant and factors that divide required basis determinants. Hence h must vanish. For the quadratic cases a checked polynomial identity gives L²−D S²=hQ. Every factor of S also divides a required basis determinant, so L/S is a square root of D in the realization field. For the cyclotomic case h itself is Φ₁₀ in one chart coordinate. The coordinate models establish sufficiency.

## Characteristic-zero obstructions

Twenty patterns force an undeclared collinearity identically. For 102, a determinant that must vanish factors entirely into a nonzero rational constant and factors dividing required basis determinants. Four of these 102 contradictions use a seven-label Fano restriction. The last two patterns force simultaneous polynomial equations h₁=h₂=0; explicit polynomials A,B satisfy A h₁+B h₂=1. The checker verifies these identities by standard-library rational polynomial arithmetic. An obstruction on a restriction also precludes the full matroid.

The enumeration and unorientability labels are due to the source catalogue. These certificates address linear representation in characteristic zero. The related weak-orientability census studies a distinct field constraint. [De Loera, Lee, Margulies and Miller](https://arxiv.org/abs/1309.7719)
