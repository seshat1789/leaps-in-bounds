# Ten projective points with two disjoint collinear triples

The computation classifies simple rank-three projective order types up to permutations of the ten labels and projective reorientation. The only zero triples are two disjoint three-element sets. Marking one of the ten elements up to automorphism gives the corresponding affine type of nine lines, with the marked element as the horizon.

| Sector | Projective types | Affine marking orbits |
|---|---:|---:|
| All abstract types | 2,720,633 | 27,192,398 |
| Rationally realizable | 2,717,254 | 27,158,685 |
| Nonrealizable over the reals | 3,379 | 33,713 |

Among the real types, 2,713,982 have trivial projective automorphism group, 3,248 have group order two and 24 have order four. The sum of reciprocal automorphism group orders is 2,715,612. Four exact nine-point realizations per realizable parent yielded 2,706,635 distinct rational extensions directly. Independently constructed integer witnesses supplied every one of the other 10,619 classes. The public solver regenerates integer coordinates directly from canonical sign words and requires no coordinates from the source catalog.

## Enumerating all extensions

Delete any of the six labels incident to the two triples. The restriction has exactly one collinear triple. The [Fukuda–Miyata–Moriyama catalog](https://arxiv.org/abs/1204.0645) has 27,696 realizable and four nonrealizable nine-point parents in that stratum. For each of these 27,700 parents, choose a pair from the six labels outside its triple. Put the new point on this pair's line, requiring every other new triple to be nonzero. Compatibility of the rank-two ray/sector states enumerates the extensions, identifying the two orientations of the new element. This uses the localization characterization of one-element extensions, also used in the one-triple census. [Single-Element Extensions, Oriented Matroids](https://www.cambridge.org/core/books/abs/oriented-matroids/singleelement-extensions/466791DE79275B100D0536B1A878C9C1)

The two independent pencil counters recover 16,388,462 labelled occurrences. A separate deletion count, marking an unrestricted point, gives 27,192,398 affine abstract types after subtracting the intersecting-triples sector.

## Canonical representatives and markings

Choose either triple as the line at infinity, choose an anchor among its three points and order the other two. The anchor's pencil orders the seven finite points without ties because no other zero triple contains that anchor. Cutting at the line at infinity leaves two possible orders, one the reverse of the other. The 24 resulting label orders are closed under every projective equivalence. In each order the anchor, the second infinite point, and the first two finite points form a projective frame. Reorient the four frame elements so all four complementary frame brackets have prescribed sign, then normalize the remaining elements with nonzero frame brackets.

The canonical key is the least tuple formed by the index of the second zero in colex order and the packed signs of all 120 brackets. The first zero is always bracket (0,1,2). All 24 candidate orders are distinct as label permutations. Each order attaining the same minimum gives an automorphism relative to the first minimizing order, and all automorphisms arise this way. Thus counting orbits of labels under these permutations gives the exact number of markings. A separate generic frame algorithm and randomized permutations and sign changes check this on a deterministic sample.

## Exclusions and constructions

The companion two-triple obstruction replay produces `disjoint.bin`. It authenticates 3,379 projective classes and 33,713 markings excluded by the 242 uniform nonrealizable seeds. It covers every class with a nonrealizable nine-element deletion. The other classes go through direct rational-coordinate reconstruction.

Choose one point from each triple as directions (1,0,0) and (0,1,0). Reorient the eight finite vectors to have final coordinate one. The pencil signs at infinity now give an x order and a y order. Each has one tie and seven distinct ranks. The original signed data also determine the 56 orientations of finite triples. Choose a strictly increasing sequence of seven integer abscissae and parameterize the ordinates by their six positive adjacent differences. Each finite determinant becomes a homogeneous linear form in these six unknowns. A strict solution can be scaled to make all sign-correct forms and all gaps at least one.

A phase-I linear program searches this six-dimensional system for each chart and choice of abscissae. Once feasible, the solver rounds and scales the ordinates to integers and restores the original vector orientations. It accepts a realization only after matching all 120 prescribed determinant signs exactly. The companion Python checker reads each saved integer witness and recomputes all 120 determinants independently. Unsuccessful searches are explicitly retained for another pass. A failure to find coordinates carries no nonrealizability conclusion.

## Reproduce

Use the two original FMM sign archives named below, the companion obstruction census's `disjoint.bin`, Python 3.10+ and Node.js 18+. The replay checks every input SHA-256. It generates `cache/eligible.bin` in deterministic hash-bucket and key order.

```sh
python replay.py --positive r_n9r3.zip --negative n_n9r6.zip --forbidden disjoint.bin --cache cache
node audit_groups.cjs cache/eligible.bin
```

Compile the supplied C# solver using .NET Framework or Mono. On Windows run

```sh
csc /nologo /optimize+ /r:System.Numerics.dll /out:Disjoint.exe Native.cs Phase.cs
python solve_all.py cache/eligible.bin cache/coordinates
```

With Mono, compile with `mcs -optimize+ -r:System.Numerics -out:Disjoint.exe Native.cs Phase.cs` and add `--mono` to the Python command. The solver writes block-level witness, failure and verification files. Run it against a fresh output directory for a full replay.

The source catalogs are due to Fukuda, Miyata and Moriyama. The one-triple and two-triple computations share their pencil enumeration and simplex implementation. OpenAI Codex with GPT-6.2 Astra researchers developed the disjoint-triple census, rational construction and checks.
