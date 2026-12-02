# Characteristics of the 4,897 rational ten-element matroids

For every simple rank-three matroid on ten elements with a rational realization, this package determines exactly which positive characteristics admit a realization over the corresponding algebraically closed field. The labels and zero-based row indices refer to the Matsumoto–Moriyama–Imai–Bremner ten-element matroid catalogue.

| Excluded primes | Matroids |
|---|---:|
| None | 4,305 |
| 2 | 531 |
| 2, 3 | 51 |
| 2, 3, 5 | 10 |

Thus 4,305 admit characteristic two, 4,836 admit characteristic three, and 4,887 admit characteristic five. All 4,897 admit every prime characteristic from seven onward. A finite extension of the prime field may be needed. The accompanying reference lists all 592 row indices with a nonempty exceptional set.

## Replay

Run Python 3.9 or later with its standard library:

    python verify.py r03n10.txt.xz ../rational-matroids/matrices.txt.xz

The checker pins both original binary inputs by SHA-256, verifies every row's prime set, and checks its numerical reference. The 66,368-byte compressed proof bundle contains 4,825 generic charts, 229 exceptional positive witnesses, 41 exceptional negative proofs, and the near-pencil row. The original catalogue is distributed by matroid-database. The rational-matrices argument is the compressed integer certificate from the rational realization package, with coordinates in the original MMIB label order. [MMIB catalogue paper](https://doi.org/10.1007/s00454-011-9388-y)

## Universal integral chart

Four points with all four brackets nonzero form a projective frame over any field. Send them to the three coordinate points and their sum. Three allowed steps put a new point at (1,s,t), at A+tB on a known secant, or at the intersection of two known distinct secants. The first step verifies the point is off the line x=0. The second covers every point of the line except B, already occupied. The intersection step verifies that its two old pairs cannot determine the same line in a valid realization. Thus every realization has parameter values in this chart over its own field. The checker retains raw integer polynomials, with no division by a constant or by a parameter even if a common factor occurs.

For a generic certificate, every prescribed zero determinant is identically zero over the integers and every basis determinant is a nonzero polynomial. Reduction modulo p kills a basis polynomial identically precisely when p divides all its coefficients. Such a p is impossible by universality. For all other p the product of the finitely many basis polynomials is nonzero over F_p. Its complement of zeros is nonempty over the infinite algebraic closure, so the complete matroid is realizable. The checker factors the integer coefficient contents and takes the union of their prime divisors. The separate nine-collinear near-pencil uses one point off a line and nine distinct points on it in any infinite field.

## Remaining charts

For the 71 remaining non-pencil rows, the supplied integer matrix realizes the same matroid modulo every prime that divides none of its nonzero determinants. This leaves 270 row–prime obligations. Each is settled exactly once.

* For each of 229 positive cases the certificate supplies ten three-coordinate columns of univariate polynomials over F_p, optionally with a nonconstant modulus H. With H, every required zero bracket is divisible by H and every required basis bracket is relatively prime to H. Substituting any root of H in the algebraic closure gives the claimed realization. Irreducibility of H is unnecessary. Without H, every zero bracket vanishes identically and the remaining nonzero polynomials simultaneously avoid zero at some field element.
* For each of 41 negative cases, a universal chart forces a required basis identically to zero modulo p, or a required zero determinant equals a nonzero constant times a product of factors. Each factor divides a required basis polynomial. Any valid realization would make every factor nonzero and the target determinant zero, a contradiction. All factor and divisibility operations are verified independently with exact modular polynomial arithmetic.

The discovery search used symbolic multivariate gcds to find usable components, then sought explicit univariate point matrices. The published verifier uses Python integer arithmetic and univariate Euclidean division in the positive witness checks and a separate sparse polynomial implementation for the universal chart checks. OpenAI Codex (GPT-6.2 Astra) assisted the enumeration and verification.
