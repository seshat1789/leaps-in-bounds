# Field characteristics for every ten-point rank-three matroid

The [table by original catalogue index](characteristics.tsv) gives the complete set of field characteristics for each of the 5,249 simple rank-three matroids on ten elements. A characteristic is included if a realization exists over some field of that characteristic, equivalently over an algebraic closure of the prime field. Exactly 4,360 patterns admit every characteristic. For every prime at least seven, the realizable patterns are exactly the 5,019 admitting a complex realization. [Characteristic-zero catalogue and original sources](../unsigned-fields)

| Characteristics admitting a realization | Matroids |
|---|---:|
| All | 4,360 |
| All except 2 | 560 |
| All except 3 | 18 |
| All except 2 and 3 | 62 |
| All except 2 and 5 | 9 |
| All except 2, 3 and 5 | 10 |
| Only 2 | 64 |
| Only 3 | 8 |
| Only 5 | 3 |
| None | 155 |

Over an algebraic closure in characteristics two, three and five, the numbers of realizable patterns are 4,442, 4,937 and 5,003. In the TSV an `all_except` row also admits characteristic zero. An `only` row lists its full set of possible primes. An empty list following `only` means that no field is possible.

Including loops and parallel elements gives 10,037 rank-three matroids on ten elements. Exactly 9,567 admit rational coordinates, 9,616 real coordinates, 9,725 complex coordinates and 9,867 a linear representation over some field. The companion catalogue identifies the simplification of every row and counts the labelled versions independently by automorphisms and a Stirling-number calculation. [Nonsimple matroids and labelled counts](../unsigned-all-rank-three)

## What the actual finite fields realize

| Field | Realizable matroids | Projective linear orbits of ten-point sets |
|---|---:|---:|
| GF(2) | 0 | 0 |
| GF(3) | 2 | 2 |
| GF(4) | 18 | 19 |
| GF(5) | 168 | 174 |
| GF(7) | 3,121 | 8,079 |

The plane over GF(2) contains seven points. The four larger counts come from exhaustive projective-frame enumerations. For GF(7), the orbits account for all 43,183,019,880 ten-point subsets of its 57-point plane. Betten, Kingan and Kingan had already reported the GF(5) count of 168. The coordinate records give a finite-field representation in the original catalogue labeling for each positive row. [Enumeration, comparisons and explicit witnesses](../small-finite-fields) · [Betten, Kingan and Kingan](https://match.pmf.kg.ac.rs/electronic_versions/Match58/n2/match58n2_511-521.pdf)

## Reproduce the certificates

The three disjoint sectors use different evidence. For the 4,897 rational matroids, universal polynomial coordinate charts determine the primes of good reduction in most cases. Explicit extension-field matrices and modular contradictions resolve the exceptions. For the 122 real-irrational or complex-only patterns, algebraic coordinates bound possible exceptional primes using norms and resultants. All 463 exceptional type–prime pairs have finite-field witnesses or universal polynomial contradictions. For the remaining 230 patterns, integral identities first bound the possible characteristics, and each surviving candidate prime is settled separately. [Rational-sector arithmetic](../rational-characteristics) · [Algebraic-sector arithmetic](../algebraic-characteristics) · [Noncomplex-sector certificates](../unsigned-finite)

Use the compressed ten-element Matsumoto catalogue from the [unsigned replay](../unsigned-fields). Run these commands from this directory. The noncomplex-sector replay uses SymPy. To reproduce the finite-plane orbit enumerations from scratch, follow the Python, NetworkX and C# instructions in the small-field package.

    python ../rational-characteristics/verify.py DATA/r03n10.txt.xz ../unsigned-rational/matrices.txt.xz
    python ../algebraic-characteristics/replay.py
    python ../algebraic-characteristics/check_sources.py DATA/r03n10.txt.xz
    python ../algebraic-characteristics/check_cubics.py
    python ../unsigned-finite/replay.py DATA/r03n10.txt.xz
    python characteristics.py --catalogue DATA/r03n10.txt.xz --unsigned ../unsigned-fields --rational ../rational-characteristics --algebraic ../algebraic-characteristics --finite ../unsigned-finite --small ../small-finite-fields --out OUT

Compare OUT/characteristics.tsv and OUT/reference.json with the files here. The join independently checks every determinant of every archived finite-field representative, locates each of the algebraic patterns by exact point relabeling, and compares the positive finite-field indices with the characteristic sets. The separate cubic replay proves that the ten cubic incidence patterns require a cubic subfield in any characteristic-zero realization, including complex models.

OpenAI Codex with GPT-6.2 Astra researchers prepared the arithmetic certificates, finite-plane enumerations and independent checks.
