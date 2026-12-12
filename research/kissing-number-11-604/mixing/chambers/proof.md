# Independent replay of the mixed 604 covering radius

Run from this directory with standard-library Python 3, with assertions enabled:

    python replay.py [path/to/station.npz]

The optional argument selects the archive. The verifier checks its SHA-256, reads the 496 rows of Construction 3 followed by the last 108 rows of Construction 1, and rebuilds all 604 signed rows from their supports. Each center is the archive's integer-pair vector divided by 12. The script writes chamber-receipt.json only after checking every bound and equality. This Python verifier adapts the independent rational chamber method written for the earlier 604 arrangement. It runs without the JavaScript verifier, its receipts, or a numerical polyhedral library.

## Bound

Use the polar defined by x·c ≤ 1/2 for each unit center c. Sort the eight absolute head coordinates and the three absolute tail coordinates separately, in decreasing order. Index each group from zero. The initial simplex contains the polar in these sorted coordinates. The axes bound the first head by 1/2. If r is the rotated tail in the verified orthonormal frame, its largest two absolute entries a≥b satisfy √2(a+b)≤1 from pure-frame rows. Thus ‖r‖²≤a²+2b²≤(a+b)²≤1/2. The sum of the eleven successive nonnegative gaps is the largest head plus the largest tail, at most 3/2.

Head sign invariance allows each support to contribute its sum of absolute heads. For each fixed tail orthant, choose the triple layers whose signed tail term is positive in that orthant. The code checks every head ordering for the two possible systems of three active layers. An actual support whose ordered ranks are componentwise smaller than a proposed rank triple gives the required upper bound on the proposed sum. For a triple covered in one, two, or three tail layers, one can add respectively the third, second, or first largest tail magnitude. Adding all eight triples of the layer containing the largest tail gives 3 times the sum of heads plus 8 times the largest tail at most 8. The head-only four-point blocks and designated pairs give the other ranked cuts. Every head triple occurs either inside a head block or with at least one signed tail, so the sum of the three largest heads minus the largest tail is at most 1.

The signed pair/frame and pure-frame constraints have true coefficient √2/3 on the unnormalized frame expression. Replacing it by 24/51 gives a rational outer bound because both signs occur, and 24/17<√2. The head tests divide all orders into three cases. All 48 signed permutations of the tails reduce to four unoriented frames. The rational clipping routine enumerates the vertices of each outer polytope, using exact rank of common tight facet normals to find adjacent vertices across each cut.

In nine cases every vertex scores strictly below q=(99−32√2)/72. The other three cases have one rational vertex above or at that threshold. For those three cases the script clips the entire polytope by one exact pure-frame inequality for each pair of frame rows, using the signs maximizing their sum at equal tails. It uses integer pairs to represent Q(√2), exact signs by integer squaring, and a facet-to-vertices incidence index. Two vertices are adjacent exactly when their common tight facets have no third vertex. After clipping there are respectively 1802, 986, and 661 vertices with one equality vertex apiece. Strict convexity of the squared norm excludes equality away from vertices.

## Equality and covering radius

In each equality case every absolute head equals (4−√2)/12 and every absolute tail equals √2/4. The source has all 256 independent head signs. Direct substitution of the eight tail sign choices in the actual 604 inequalities admits precisely (+,−,−) and (−,+,+) in zero-based Station tail columns (1,6,8), each with 27 tight rows. Consequently the polar attains q at exactly 512 points. The maximum angular distance to the nearest center on the unit sphere is arccos(1/(2√q)), attained in those 512 normalized directions. Positivity of the support function follows from the signed head axes and spanning signed pure-frame rows.

The replay completed with exit code zero on 12 December 2026. Station supplied the configurations. OpenAI Codex derived and verified this calculation.
