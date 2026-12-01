# Obstructions for three or four triples with a common point

Here every dependent triple contains the same label p. Each is the join of p and a different pair of the other nine labels, and these pairs are disjoint. The uniform ten-point seed projection gives 3,882 nonrealizable projective types with three such triples (38,721 affine markings) and 571 with four triples (5,706 markings).

| Dependent triples | FMM class after deleting p | Projective types | Affine markings |
|---:|:---|---:|---:|
| 3 | Realizable | 3,814 | 38,059 |
| 3 | Nonrealizable | 68 | 662 |
| 4 | Realizable | 569 | 5,686 |
| 4 | Nonrealizable | 2 | 20 |

## Replay

Supply the seed-proofs.jsonl.gz from the one-triple package. Python 3.10+ and Node.js 18+ suffice with assertions enabled.

    python replay.py --cache cache --seeds seed-proofs.jsonl.gz --positive r_n9r3.zip --negative n_n9r6.zip

The [positive sign archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [negative dual sign archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) accompany the [Fukuda--Miyata--Moriyama classification](https://arxiv.org/abs/1204.0645). Omit --positive and --negative to download the pinned archives. The independently recomputed seed proof pack supplies the previously identified uniform obstructions; its SHA-256 and the four output hashes appear in reference.json.

## Why the enumeration works

For each uniform seed, a single candidate triangle is collapsible if the two surviving products in every affected pivoted three-term Grassmann--Pluecker relation have opposite signs. At a pivot other than p at most one collapse changes a relation. At p, a relation on four other labels can include one selected pair or two disjoint selected pairs. If it contains two selected pairs, they belong to the same matching and zero precisely the same product. The individual collapse test therefore suffices for any family of disjoint selected pairs. Conversely, if an individual test fails the second selected pair cannot correct the two same-sign surviving products. There were 7,557 valid seed/star occurrences on three pairs and 1,386 on four pairs.

Every collapsed triple has private points which belong to no other collapsed triple. In a hypothetical straight realization, successively moving one private point slightly to the required side of its join with p restores the desired bracket sign. Each move preserves the remaining zero brackets and all previously nonzero brackets. Any desired assignment on the selected triples is attainable in this way, including the forbidden seed. All 8,943 occurrences separately retain direct biquadratic-final-polynomial contradictions: every compared monomial is nonzero and the product still has at least one strict factor. The replay verifies the seed weights with integer arithmetic and checks these conditions on every occurrence.

Deleting p yields a uniform nine-label parent. Its 144 marked-pencil orders identify the FMM class and explicit signed relabelings. Each transported 36-sign suffix is minimized over parent automorphisms and the antipodal sign of the deleted point. A separate generic four-point-frame canonicalizer groups every candidate independently. Their partitions agree in both directions. Each 22-byte output record gives the FMM index, zero mask, positive mask, number of marking orbits and stabilizer size (little-endian iQQBB). All four streams matched the corresponding complete independent star enumerations, including both trailing bytes. The entire previous 420,713-type obstruction catalogue has exactly the same 3,882 and 571 members of these strata.

This package supplies verified exclusions. Realizability of complementary classes is tested by the separate integer-witness construction. Computation and software were produced with OpenAI GPT-6.2 Astra.
