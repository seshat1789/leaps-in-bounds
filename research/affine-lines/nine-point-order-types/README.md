# Nine-point planar order types by field of realization

Count simple rank-three affine order types up to permutations and reflection. The points span the plane. A degenerate type has a collinear triple.

| Sector | Abstract | Real | Rational | Nonreal |
|---|---:|---:|---:|---:|
| Uniform | 158,830 | 158,817 | 158,817 | 13 |
| Degenerate | 15,137,436 | 15,129,176 | 15,129,161 | 8,260 |
| Total | 15,296,266 | 15,287,993 | 15,287,978 | 8,273 |

Fukuda, Miyata and Moriyama published the exact real total of 15,287,993 in Theorem 1.2(a) and the complementary count of 8,273 nonrealizable types. The replay below reproduces those counts from their projective classification and separates the 15 necessarily irrational chart types. The earlier uniform enumeration gives 13 nonrealizable types in general position. [Fukuda, Miyata and Moriyama](https://link.springer.com/article/10.1007/s00454-012-9470-0) · [Finschi and Fukuda](https://www.cs.mcgill.ca/~fukuda/download/paper/cgspc020924.pdf)

## Reproduction

Run Python 3.10+ and Node.js against the two original FMM archives. The driver checks their SHA-256 values, dualizes the 274 rank-six negative records and takes all 460,779 rank-three positive records in their original order. Perles is identified by its full signed word. The rank-three positive archive uses zero-based index 456115 for this record. The original classification and its realizations are due to FMM. This replay and its documentation were prepared with OpenAI Codex.

    python replay.py --positive r_n9r3.zip --negative n_n9r6.zip --out result.json

Compare the resulting JSON with reference.json. The two archives are available via the authors' [archived data site](https://web.archive.org/web/20110722082205/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/).

Add `--independent-csc csc` for the separate signed-circuit and projective-frame audit of every nonrealizable class and the Perles configuration. With Mono, use `--independent-csc mcs --mono`. This check independently recomputes 13 uniform and 8,260 degenerate nonrealizable order types and the 15 Perles chart orbits.

## Counting affine charts

An open chamber of the dual projective arrangement specifies a tope up to overall reversal. Reorienting its signs to positive gives the associated acyclic order type. Two chambers give isomorphic order types precisely when a signed projective automorphism interchanges them. For rational projective points every open chamber contains a rational linear functional. Normalizing the point coordinates by that functional gives a rational affine realization. Conversely, an affine realization homogenizes over the same field. Thus the FMM projective arithmetic status passes to every chamber orbit. Perles supplies the only real class requiring irrational coordinates, with 15 orbits in 26 chambers.

The pencil code enumerates signed automorphisms by mapping a pencil in both cyclic orders and trying compatible orders within tied directions. It checks all brackets when accepting a candidate. Euler's projective arrangement formula counts chambers for trivial groups. For other groups the chamber code enumerates incident sectors around every two-label intersection using the sign of the first nonzero term in successive small perturbations. Every chamber touches a vertex. The code checks the full enumerated chamber count against Euler, checks preservation under each signed action and uses Burnside averaging. The disconnected near-pencil has 16 chambers and one orbit under its 32 signed actions. The final sum independently recovers the catalogue total 15,296,266.
