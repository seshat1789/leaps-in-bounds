# Ten-point subsets containing a Perles configuration

In the finite projective plane PG(2,q), how many unordered ten-point subsets contain a nine-point Perles configuration? The counts here distinguish different subsets of the plane, including subsets related by projectivities. Let G = (q³−1)(q³−q)(q³−q²)/(q−1), the order of PGL(3,q). Write B = G/4 in characteristic 5 and B = G/2 otherwise. The answer when the base exists is

| Characteristic | Number of distinct ten-point subsets |
|---|---:|
| 2 | B · (q² + q − 409/30) |
| All other characteristics | B · (q² + q − 44/5) |

The answer is zero when the base has no realization over F_q. For q = pᵉ, the base exists precisely when p = 5, p ≡ ±1 modulo 5, or e is even. For example, the formula gives **192,528** subsets of PG(2,4), **1,971,600** of PG(2,5), and **1,723,752,576** of PG(2,9).

## Counting each subset once

The two normalized roots describe one unlabelled projective orbit of bases. Its stabilizer has order 4 in characteristic 5 and 2 elsewhere, so the plane contains exactly B distinct nine-point bases. [Orbit and stabilizer proof](../../free-perles/orbits/README.md)

For a fixed base let nᵢ be the number of placements of a tenth point giving catalogue row i. Let dᵢ be the number of deletions of one point from row i that leave the nine-point Perles incidence pattern. Every subset of this type is counted once for each of its dᵢ bases. Double counting pairs consisting of a base and a containing subset gives exactly **B · nᵢ / dᵢ** literal subsets of type i. The two placement tables supply nᵢ for all 21 types. [Sixteen real types](../README.md) · [Five additional types](../exceptional/README.md)

Testing every deletion shows that dᵢ = 1 for seventeen types. The four exceptions are as follows.

| Catalogue row (zero-based) | Perles deletions dᵢ | Placements nᵢ |
|---:|---:|---|
| 3680 | 6 | 1 in characteristic 2, otherwise 0 |
| 4600 | 2 | 4 in characteristic 2, otherwise 0 |
| 4942 | 2 | 4 in characteristic 2, otherwise 0 |
| 6797 | 5 | 1 in every admissible field |

Before removing repetitions there are q² + q − 8 choices for the tenth point per base. Summing nᵢ / dᵢ reduces this by 4/5 in every admissible field. In characteristic 2 it also reduces it by 5/6 + 2 + 2. This gives the two displayed formulas.

## Verification

Run `python replay.py /path/to/r03n10.txt.xz` in this directory of the research fork. The verifier checks the original catalogue file hash, reconstructs the twenty-one placement counts, and tests deletion isomorphism by matching the full triple-incidence pattern. It also checks the aggregate formula against the row-by-row sum at seven field sizes. [Replay script](replay.py) · [Original catalogue file](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz)

Run `node direct-f4.cjs` for a standalone check without the catalogue. It applies all 60,480 projective transformations in PG(2,4) to a base, deduplicates the 30,240 resulting nine-point sets, and adds each remaining point. It finds 60,480 ten-point subsets with one deletion, 120,960 with two, 6,048 with five and 5,040 with six, giving 192,528 in total. [Direct subset enumeration](direct-f4.cjs)

Run `node direct-f5.cjs` to enumerate the other exceptional characteristic. For a fixed horizon, the verifier constructs all affine frames with the unique root t = 3 and obtains 3,000 distinct bases. Moving the horizon through all 31 lines gives 93,000 bases. Adding one point yields 1,953,000 subsets with one deletion and 18,600 with five, for a total of 1,971,600. [Direct enumeration in PG(2,5)](direct-f5.cjs)

OpenAI Codex prepared this certificate. A separate GPT-6.2 Astra researcher independently checked the four deletion multiplicities and the explicit PG(2,4) enumeration.
