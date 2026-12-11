# A 962-point subset with maximum completion size 1,154

The rational 13-dimensional packing contains a distinguished 1,106-point subset from Leech and Sloane's P13a packing. It consists of 816 horizontal points on 51 four-coordinate supports, 144 middle points at each of two heights, and two poles. The other 48 points complete the published configuration. Two deletion results hold for arbitrary **real** unit vectors with pairwise inner products at most 1/2. [Witness and construction](../README.md) · [Earlier cap covering](../core.md)

* Fix any 1,105 of the 1,106 core points. At most 49 points can be added. Every completion attaining 49 must restore the deleted point.
* Fix the two poles, all 288 middle points and all sixteen signs on 42 specified horizontal supports. These 962 fixed points admit exactly 192 additions. Every completion of that size must restore the released 144 horizontal points. Either of the two deletion lists below works.

| Released supports | Twelve-bit masks, with the first witness coordinate in bit zero |
|---|---|
| A | 142, 417, 533, 834, 1124, 1304, 2256, 2600, 3075 |
| B | 197, 402, 550, 777, 1192, 1616, 2076, 2400, 3075 |

The same witnesses give a matching lower bound in each case. The global 13-dimensional kissing number remains open.

## Horizontal deletions

For a compatible unit vector write its sorted absolute horizontal coordinates as y₁ ≥ … ≥ y₁₂, its absolute height as z, and set L = Σyᵢ and Sₖ = Σᵢ≤ₖ yᵢ. Use the 48 open spherical caps of radius 30° centered at (±5eᵢ, ±2)/√29. Outside all these caps, 15y₁ + 6z ≤ 3√87/2 < 14. A compatible set contributes at most one point to each cap by the angular triangle inequality.

The poles give 2z ≤ 1. At matching height the middle words can agree with any horizontal sign pattern on the largest coordinate with at most three mismatches elsewhere. They can also agree on the largest five coordinates with at most five mismatches elsewhere. Each selected word has signed horizontal sum plus 2z at most 2. Thus two further inequalities are

    L − 2(y₂+y₃+y₄) + 2z ≤ 2,
    L − 2(y₆+y₇+y₈+y₉+y₁₀) + 2z ≤ 2.

The following five increasing tuples r give Σⱼ yᵣⱼ ≤ 1.

    (1,2,9,10), (1,5,6,9), (1,6,7,8), (2,3,5,12), (3,4,6,7)

For each coordinate ordering, some retained block has at least j coordinates among the first rⱼ, simultaneously for j = 1,2,3,4. The retained matching sign row bounds the sum of those four magnitudes by 1. The checker enumerates all nested coordinate subsets of the indicated sizes. It finds at least two eligible blocks before a single deletion and a surviving eligible block after deleting either entire list A or B. These statements cover ties by choosing any sorting order.

On the polytope defined by these nine inequalities and the nonnegative sorted gaps, the only unit vertex has y₁ = y₂ = y₃ = y₄ = 1/2 and y₅ = … = y₁₂ = z = 0. Every other vertex has squared norm at most 251/252. The polytope is bounded by the cap and pole inequalities. Strict convexity of squared norm excludes a nonvertex from attaining one.

Every four-subset outside the 51 original supports meets some retained support in three positions for either list. Its matching sign row therefore has inner product 3/4. For a single signed deletion, at least one of the two sign completions on such a support survives. On one of the 51 supports, every signed point still present excludes itself with inner product 1. Thus the deleted signed points are exactly the feasible directions outside the 48 caps. Counting them proves the horizontal claims.

## Pole deletions

Here both poles may be removed together. The original horizontal and middle rows still imply inequalities 3–7 of the earlier proof. Signed convex combinations of the matching-height middle words yield the following extra inequalities. [Five common inequalities](../core.md)

* On a signed top-four subset, if a certified signed triple there contains the largest coordinate, then y₁+y₃+y₄+2z ≤ 2.
* Otherwise the convex hull contains 3/4 times the whole signed four-coordinate indicator, giving 3S₄+8z ≤ 8. For either sign of any fifth coordinate, at least two of the other three top-four coordinates form certified triples with it and the largest. One of those two ranks at least as high as third, giving y₁+y₃+y₅+2z ≤ 2.

The replay checks every combination coefficient, each of the 15,840 signed top-four and distinguished-largest cases per height up to central symmetry, and all fifth-coordinate choices in the 120 exceptional cases. In each branch the sorted polytope outside the caps is bounded and has a unique unit vertex, the unsigned pole. All other vertices have squared norm at most 3109/3136. The two poles are therefore the only possible additions outside the 48 caps. Removing one pole permits 49 additions. Removing both permits 50. Equality restores every removed pole.

## Middle deletions

A middle point has the form p = (w, 2h)/4 for twelve signs w and a sign h. At each height every five-coordinate sign pattern occurs at least twice. For every twelve-bit mask there are at least two words within Hamming distance three, except when the sole such word is the mask itself. When a matching-height word within distance three survives, all the inequalities of the earlier core proof apply, giving squared norm at most 125/128 outside the caps. Otherwise the signs of the proposed vector agree with p, so L+2z = 4p·x. For a point outside the open 30° cap about p this gives 2L+4z ≤ 4√3 < 7. Substituting this bound for inequality 4 of the earlier core proof again gives squared norm at most 125/128. Five-coordinate coverage survives in both branches. The 49 caps therefore cover every feasible unit vector. [Original inequalities](../core.md)

In fact only p can occupy the additional cap. For x ≠ p write δ = 1−p·x and set wᵢxᵢ = 1/4 + δdᵢ and hx₁₃ = 1/2 + δe. Taking the two inner products gives Σdᵢ+2e = −4 and Q = Σdᵢ²+e² = 2/δ. The pole imposes e ≤ 0. Each horizontal block B supplies a contact with Σᵢ∈ᴮ dᵢ ≤ 0. The fractional covers in the earlier proof give a nonpositive sum on every nine-subset. Sort the signed dᵢ in descending order. The sum of the top nine and hence the sum of the top eleven is nonpositive. Since Σdᵢ ≥ −4, each dᵢ ≥ −4. The top-nine bound then gives each dᵢ ≤ 32.

For a retained contact q let v be its length-44 integer vector with signs changed by (w,h). Eliminate e in q·(x−p) ≤ 0 to obtain the affine slack

    s(d) = 4v₁₃ + Σᵢ(v₁₃−2vᵢ)dᵢ ≥ 0.

Divide its coefficients by their positive common divisor. With D = 10⁹, add the supplied nonnegative multiples of products of two such slacks to 4DQ. The resulting polynomial bounds 4DQ above. Evaluating its coefficients with |dᵢ| ≤ 32 gives Q ≤ 36000093060/4000000000 < 10 for all 17 representative sections. The replay verifies this using exact interpolation and checks that 32 signed permutations preserve the whole core and carry the representatives onto all 288 middle centers. This proves δ > 1/5 and p·x < 4/5. Hence a maximum completion must restore p.

## Reproduction

From this directory run the following with Node.js and Python 3.10 or later. Both verifiers use only standard libraries.

    node replay.cjs
    python middle.py

The first checks the SHA-256 of the witness, all 665,281 pairwise inner products, all incidences and convex-combination tables, and each extremum by integer elimination. A vertex with k positive gaps needs k independent active inequalities restricted to those gaps. The horizontal case enumerates 497,420 candidate bases. The second verifier recomputes every displacement bound for the middle centers. An independent algorithm clips the polytopes by halfspaces and uses exact ranks to recognize edges. Run it with each of the arguments below.

    python check_vertices.py horizontal
    python check_vertices.py pole-regular
    python check_vertices.py pole-exceptional
    python check_vertices.py middle-regular
    python check_vertices.py middle-exceptional

The respective distinct vertex counts are 689, 476, 677, 449 and 474. OpenAI Codex derived and verified these deletion results in December 2026. The 1,154-point real lower bound is due to Zinoviev and Ericson. [Original bound](https://www.mathnet.ru/eng/ppi457)
