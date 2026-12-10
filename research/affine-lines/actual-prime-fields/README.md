# Prime-field representation of 87 ten-point incidence types

For these 87 unsigned simple rank-three matroids, `rules.json` decides representation over the actual prime field Fₚ for every prime p. The rule uses the incidence key from the characteristic-zero catalogue. For p=2 the result is always false, since its projective plane has only seven points.

For odd primes, use the rule below, then apply the specified overrides. All 30 overrides occur at 5 or 7.

| Source types | Default condition | Natural density of representing primes |
|---|---|---:|
| 55 with minimal field Q(√−3), 20 with Q(i), 1 with Q(√−7) | The Legendre symbol (D/p) equals +1, with D=−3, −1 or −7 | 1/2 |
| 1 with minimal field Q(ζ₅) | p≡1 modulo 5 | 1/4 |
| 9 non-Galois cubic patterns | The listed cubic has a root in Fₚ | 2/3 |
| 1 cyclic cubic pattern | The listed cubic has a root in Fₚ | 1/3 |

At p=5, 15 default positives fail and one default negative succeeds. At p=7, 13 default positives fail and one default negative succeeds. The row-wise `overrides` values give the actual answers. Cubic coefficient lists are in ascending order. The Legendre symbol is zero when p divides D.

## Query and verify

To query a row, supply its catalogue shape key and a prime. For example, the cyclotomic type has a representation over F₁₁.

```sh
python decision.py f00000090040800003020004800100 11
```

To replay every certificate, provide the sibling characteristic-zero complex-field and algebraic-closure packages. They supply the universal necessity proofs, fixed coordinate matrices, and earlier modular obstruction certificates.

```sh
python replay.py --complex-sector /path/to/complex-incidences --algebraic-closure /path/to/prime-fields
```

## From characteristic zero to prime fields

An earlier universal projective-frame chart proves that each realization must contain a square root of D, a root of Φ₁₀, or a root of the indicated irreducible cubic. The reduction must preserve this necessity. The verifier collects prime divisors of all rational coefficient denominators, of scalar units required nonzero, and of leading coefficients of divisors in the polynomial division certificates. Outside these primes the chart identities, the divisions of required nonzero basis determinants, and the proof that a denominator stays nonzero all reduce validly. The quadratic list also accounts for two, ramification, the leading coefficient and discriminant of the witness modulus. For the cubic the primitive integral polynomial agrees on both sides; a nonmonic leading coefficient is explicitly accounted for.

For sufficiency, the coordinate polynomial for each basis has nonzero resultant with the witness modulus, and every prescribed collinearity is integrally divisible by the modulus. Outside the remaining prime divisors, specialization at any root of the modulus **in Fₚ** supplies the ten projective points in that field. In the quadratic case existence of such a root agrees with the indicated square class. In the cyclotomic case it agrees with existence of an element of order ten outside characteristics two and five. New cubic coordinate matrices in `cubic-models.json` use the very same primitive cubic forced by the corresponding universal chart.

Together these reductions give 379 candidate boundary pairs. The replay verifies 181 explicit prime-field matrices, 79 projective-plane size obstructions at two, 33 obstructions inherited from algebraic closure, 25 applicable necessity tests, and 61 negative exhaustive chart enumerations. In the last set the replay visits every field value of every free chart variable, including every rational point that could realize the complete incidence pattern. The largest separate bound was 23⁴ parameter assignments. The resulting 30 overrides are exactly the departures from the defaults in `rules.json`.

## Densities

For unramified primes, a polynomial has a linear factor precisely when Frobenius fixes a root. The Chebotarev density theorem gives the proportion of Galois-group elements fixing at least one root. Finite exceptions leave this density unchanged. The nontrivial quadratic character splits half the primes. The cyclotomic field has a regular action of its order-four Galois group. The discriminants of the ten primitive cubics are −23 (eight cases), −44 and 49. The nine nonsquare-discriminant cubics have Galois group S₃, whose identity and three transpositions fix a root. The square-discriminant irreducible cubic has group C₃, whose identity alone fixes a root. [Stevenhagen and Lenstra, *Chebotarëv and his density theorem*](https://pub.math.leidenuniv.nl/~lenstrahw/PUBLICATIONS/1996d/cheb.pdf)

A separate certificate gives the exact prime-field rule for the free ten-point extension of the Perles configuration, catalogue row 3671. [Proof and replay](free-perles/README.md)

For all sixteen real ten-point types containing a Perles deletion, the catalogue now gives the exact number of placements over every finite field. [Perles extension table and verification](perles-family/README.md)
