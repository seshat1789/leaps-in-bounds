# One four-point line and one three-point line

This calculation classifies simple rank-three projective oriented matroids on ten elements with exactly two lines containing more than two points, of sizes four and three. The two supports can share at most one label. A marking is the orbit of a distinguished projective element under relabeling and reorientation. Dualizing at the marked element produces the affine nine-line type.

## Reproduction

Use Python 3.9+, Node.js 18+, and a C# compiler with System.Numerics. Supply the verified seed-proofs.jsonl.gz file from the one-triple package. The two original FMM archives may be supplied explicitly or downloaded by catalog.py from its pinned Wayback URLs. Run in the directory containing the scripts.

    python replay.py --cache results --seeds ../one-triple/seed-proofs.jsonl.gz --positive r_n9r3.zip --negative n_n9r6.zip --csc csc --independent-groups

On Linux with Mono use --csc mcs --runner mono. Keep Python assertions enabled. The native output is a stream of explicit signed integer homogeneous point coordinates. Python independently checks all 120 determinant signs for each realization and reconciles the complete packed stream with the class keys. Source proof inputs, computed class stream checksums, and pass summaries are in catalog.py, replay.py and reference.json.

## Counting and certification

Delete an unshared label of the three-point line. The four-point line survives, and all other triples become independent. The FMM census contains 2,301 such nine-point types. For every ordinary old pair, enumerate all compatible signed localizations with the added label on that pair and retain extensions with exactly one new zero. This supplies every target type, including every choice of distinguished mark after its automorphisms are recovered.

The four-point line and three-point line are distinguished by size. To canonicalize, use each ordered adjacent pair a,b of the four-point cyclic order with neither on the three-point line, then both orientations of the order of the six outside labels in the pencil at a cut at the four-point line. This supplies a nonzero signed projective frame. Minimize the position of the fifth zero followed by the normalized signs. Minimizers recover stabilizer size and orbits. The separate group checker starts instead at each label on neither rich line, takes both orientations and all cyclic starting positions in its nine-element pencil, and minimizes the two support colorings and signs. It checks every class, stabilizer size and marking count.

For obstructions, independently verify all 242 uniform biquadratic proof certificates. Set every triple on the four-point support and the indicated short triple to zero. A proof survives if all its nonzero product factors survive and at least one of its original strict inequalities stays strict. The resulting signed key must also occur in the complete abstract universe. This gives direct nonrealizability proofs record by record.

For realizations put an unshared point p of the four-point support and an unshared point q of the three-point support on the line at infinity. Their incidence constraints become three equal ordinates and two equal abscissae, respectively. Test positive integer gaps between distinct abscissae, and use phase-I linear programming on the five differences between the six distinct ordinates. Each strict nonzero determinant then gives a linear inequality. Only independently verified integer outputs enter the real count. The abstract input streams, proof exclusions and accepted rational witnesses form disjoint sets.

| Intersection at a label | Abstract projective | Rational projective | Nonreal projective | Rational marked | Nonreal marked | Rational reciprocal-group mass |
|---|---:|---:|---:|---:|---:|---:|
| No | 221,376 | 221,263 | 113 | 2,211,502 | 1,122 | 221,122 |
| Yes | 895,981 | 895,207 | 774 | 8,950,180 | 7,713 | 894,892 |

The two shapes together require 133,976,400 integer determinant comparisons for the accepted witnesses. The abstract input came from Fukuda, Miyata and Moriyama, [Complete enumeration of small realizable oriented matroids](https://arxiv.org/abs/1204.0645). The separate one-triple seed package supplies the nonrealizable uniform certificates.

An optional independent raw count checked every eligible nine-point parent. Compile IndependentCounts.cs as Counts.exe, then run the following using the same cache as the main replay. Compare the output files as lists of text lines. Their 2,301 lines match individually. The SHA-256 of the UTF-8 output with LF endings and a final newline is b0a8cee962d4c9e3ffb6375333b5cfe3a0ba72b6371af5ab65509178e2bbf592.

    node control.cjs results
    Counts.exe results/positive-parents.txt results/positive-cs.txt

Each row gives the zero-based FMM parent index, followed by its disjoint and intersecting raw signed-extension counts. The totals are 675,225 and 1,822,696.
