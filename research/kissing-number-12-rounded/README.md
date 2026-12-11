# Reproducing the rounded 841-point certificate in dimension 12

Takhanov, Assylbekov and Yun found a configuration of 841 directions in dimension 12. Their decimal coordinates have sufficient clearance to round every coordinate to eight decimal places before normalizing the rows. The minimum squared length of the resulting integer rows is 9,999,999,841,505,744. Twice their greatest off-diagonal inner product is 9,999,998,824,357,646. Normalization therefore gives 841 unit vectors with every pairwise inner product strictly below 1/2. [Published coordinates](https://github.com/k-nic/841_in_12D/blob/eba37f0368f62828780d1f9d90315b367d2a612f/gram841_coordinates.txt)

Download that exact file and run

    python generate.py gram841_coordinates.txt generated

The script uses Python's standard library. It checks SHA-256 `995264fe8be616cc546f04ef542dbf4ef6effe9ba5dfa4ceec1aa7e069f476a9`, parses decimals as rationals, multiplies by 100,000,000 and rounds to nearest with ties to even. It independently checks every norm and all 353,220 pairs before writing `Data.lean` and `Checks.lean`. The latter splits the unordered pairs into 31 batches.

The Lean data represent each row by three integers. Add 100,000,000 to each coordinate. Record these twelve nonnegative digits in both directions in base 2⁶⁴, and record twice the offset times their sum. The middle digit of a forward encoding multiplied by a reverse encoding gives the shifted inner product. The coefficients in this product are small enough to prevent carries. The proof checks each encoding against its decoded coordinates, removes the offsets algebraically and verifies each pair by kernel computation. A separate geometric lemma normalizes rows whose squared norms are at least 99,999,995² and whose distinct inner products are at most half that threshold.

Alexander Ross Cohen gave an earlier kernel-checked certification of the original decimal directions. OpenAI Codex wrote the rounded-direction proof and reproduction script independently for the Leaps in Bounds statement. [Cohen's formalization](https://github.com/OtherMindset/congress-lean/tree/12541786c84e7b10874f07326290fad394689128/lean/kissing-numbers/D12_lower_841)
