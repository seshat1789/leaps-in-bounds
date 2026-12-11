# Exact covering radius of the 604-center configuration in dimension 11

Let C be the Bianchi et al. 604-point unit spherical code, in the coordinates of Baker's exact integer-pair file. Its spherical covering radius is **arccos(1/√3)**, approximately 54.7356 degrees. Consequently no unit vector can be adjoined while keeping its angle at least 60 degrees from every point of C.

There are exactly **64** farthest points on the unit sphere. Their three nonzero coordinates are independently ±1/√3, all in the first eight positions. In the source file's one-based indexing the eight supports are

    126, 134, 158, 238, 247, 357, 456, 678.

Each farthest point has 51 nearest centers. The claim fixes this specific arrangement of 604 centers.

## Replay

From this directory run

    node sharp.cjs

The verifier reads only the original public coordinate file, by default at ../../source/einstein604-d11-N604.json. Its first argument may instead give a path to that file. It checks SHA-256 25b0cd72351462ee3f74d10621212735d91d94161b8757c405b83e406786b6e6, all support/sign relations used below, 40,320 head-coordinate orderings, and 12 exact vertex enumerations. It then tests all 448 signed head triples directly against all 604 source vectors. The output is preserved in sharp-output.json. The proof arithmetic uses integers only.

## Polar geometry

Set P={x in R^11 : x·c ≤ 1/2 for all c in C}. For a unit direction u, its radial extent in P is 1/(2 max_{c∈C} u·c). The code is centrally symmetric and spans R^11, so the denominator is positive in every direction. We establish that the maximum squared norm in P is 3/4. The radial formula gives the covering radius and identifies the maximizing directions.

Write x=(h,t) with eight head coordinates and three tail coordinates. Sort their absolute values separately as y₁≥...≥y₈≥0 and z₁≥z₂≥z₃≥0. All head sign choices in each support constraint occur in the source.

* The eight head axes give y₁≤1/2.
* The four designated head pairs are {1,7}, {2,5}, {3,6}, {4,8}. For the union of any two designated pairs, the sum of its four head magnitudes is at most 1.
* For each tail position j there are eight head triples T in its layer. Each imposes ∑_{i∈T}|hᵢ|+|tⱼ|≤1. Every head coordinate belongs to three triples of every layer. In particular 3∑yᵢ+8z₁≤8.
* Let U have rows (2,1,2), (2,−2,−1), (1,2,−2), and put r=Ut/3. Since UUᵀ=9I, the two tails have equal norm. For each designated head pair with magnitude sum s, the signed pair-plus-frame rows give s+√2 |rⱼ|≤1 for every j. The pure frame rows give √2(|rᵢ|+|rⱼ|)≤1 for every i≠j.

The last inequalities imply ‖t‖≤1/√2. Indeed, if the two largest |r| are a≥b, then ‖r‖²≤a²+2b²≤(a+b)²≤1/2.

## The twelve rank cases

For a (one-based) tuple (k₁,...,kₘ), a head subset of size m qualifies if its increasingly sorted ranks are componentwise at most that tuple. Its magnitude sum is then at least yₖ₁+...+yₖₘ. The verifier checks the following finite implications by enumerating every head order.

| Required support | Qualifying tuples |
|---|---|
| One designated pair | 18, 27, 36, 45 |
| A union of two designated pairs | 1278, 1368, 1458, 2367, 2457, 3456 |
| A triple in each individual tail layer | 138, 147, 156, 237, 246, 345 |
| A triple in the union of any two tail layers | 137, 146, 236, 245 |
| A triple in the union of all three tail layers | 136, 145, 235 |

The last three rows yield triple rank inequalities with added terms z₁, z₂, and z₃, respectively. A support of the triple layers or a three-coordinate subset of a head block always qualifies for 124, giving y₁+y₂+y₄≤1.

Partition head orders into three cases. If the two leading positions form a designated pair, use their sum y₁+y₂ in every pair-plus-frame constraint. Otherwise every layer contains a triple through these two positions, yielding y₁+y₂+y₈+z₁≤1. In that case, if the leading four positions contain a designated pair, its sum is at least y₃+y₄. If they contain none, a triple in the union of the layers qualifies for 124, so y₁+y₂+y₄+z₃≤1.

For the tail, write t as a signed permutation of z. Applying its signed permutation to the columns of U produces 48 matrices. Row signs and row permutations preserve all frame constraints. Canonicalizing these rows leaves four matrices M. For each matrix and each of the three head cases all inequalities above are linear in the sorted coordinates after expanding absolute-value signs. In the frame constraints use the rational lower approximation 24/17<√2, which follows from 576<578. This enlarges each chamber. For example, each pair-plus-frame constraint becomes 51s+24ε(Mz)ⱼ≤51 for both ε=±1.

## Exact vertices and equality

Take the eight consecutive nonnegative head gaps, followed by the three consecutive nonnegative tail gaps. Their sum is y₁+z₁≤1/2+1/√2<2. Start from the 11-dimensional nonnegative simplex with gap sum at most 2, then intersect successively with the integer halfspaces in each chamber.

The verifier uses the double-description method in homogeneous integer coordinates. The vertices retained by the next halfspace survive; each edge crossing its boundary contributes its unique intersection point. Two vertices form an edge exactly when no third vertex lies on every one of their common tight inequalities. Indeed, the face cut out by these common equalities is the smallest face containing the two vertices. If its only vertices are the given two it is their segment. An edge has codimension ten, so fewer than ten common active inequalities rules out adjacency. All constructed intersections and checks are exact.

The 12 vertex counts, with head cases as columns, are

    1322  1415   893
    1256  1355   809
    1440   822   549
    1904  1326   849

Every resulting vertex has squared norm at most 3/4. In all twelve relaxations the only sorted equality vertex has three head magnitudes 1/2 and eight remaining coordinates zero. The squared Euclidean norm is strictly convex, and sorting-gap coordinates are related by an invertible linear change to the original coordinates within each chamber. Thus any equality point must be this vertex in sorted coordinates.

Finally enumerate all three-element head supports and all eight signs. The tail vanishes, so this check uses only rational head coefficients. Exactly the eight supports stated above permit every one of their sign choices, each at squared norm 3/4. Every other support fails. Normalizing these polar vectors proves the equality classification and the covering-radius claim.

OpenAI Codex derived this covering calculation from the Bianchi et al. configuration using Baker's exact coordinates.
