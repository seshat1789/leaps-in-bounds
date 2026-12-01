# Certified nonrealizable three-triple types on ten projective points

Starting from the 242 uniform nonrealizable oriented types, this package enumerates specializations with three dependent triples. Every one of the occurrences in the table retains a strict biquadratic-final-polynomial contradiction. The five rows describe how the triples meet. A marking distinguishes any one of the ten points up to automorphism.

| How the triples meet | Seed occurrences | Distinct projective types | Distinct affine markings |
|---|---:|---:|---:|
| Pairwise disjoint | 837 | 580 | 5,724 |
| Just one pair meets | 11,211 | 4,930 | 49,268 |
| Two pairs meet | 32,515 | 17,142 | 171,328 |
| All meet at one point | 7,557 | 3,882 | 38,721 |
| Each pair meets at a different point | 13,980 | 6,891 | 68,834 |
| Total | 66,100 | 33,425 | 333,875 |

Each seed proof is verified from its signed word and weighted bracket inequalities. A collapsed triple must be admissible on each of its three pencils. Take three such triples whose pairwise intersections have at most one element, set their determinants to zero, and retain every other sign. To certify the negative result directly, the factors on both sides of each compared product stay nonzero and at least one strict inequality keeps a nonzero third product. Projective-frame canonicalization identifies equivalent signed words and counts the label orbits.

With the sibling folders present, run the following command using Python 3 and Node.js. The seed archive is supplied by [one-triple](../one-triple). The exact inequality verifier is in [star-obstructions](../star-obstructions), and the signed canonicalizer is in [long-flat](../long-flat).

    python three_obstructions.py --seeds ../one-triple/seed-proofs.jsonl.gz --cache OUTPUT

The five output JSONL files contain one record per projective type, with the original seed index, the collapsed triple indices, a signed representative, a canonical key and the number of markings. The totals only establish exclusions. Rational realizability of the complementary types needs separate signed-coordinate certificates.
