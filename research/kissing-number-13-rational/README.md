# Rational kissing configuration in dimension 13

These 1,154 unit vectors have rational coordinates in dimension 13. The ordinary kissing-number lower bound is due to Zinoviev and Ericson (1999). The rational realization keeps 1,106 points from Leech and Sloane’s P13a construction and rotates 48 replacements in three four-dimensional blocks. Each row of `1154.txt` is an integer vector of squared norm 1,936. Divide by 44 for unit coordinates. [Leaps in Bounds submission and construction](https://github.com/daniel-munro/leaps-in-bounds/pull/457).

The calculations below cover construction, saturation and the maximum extension of a fixed core.

- To reconstruct the integer coordinates, download the [pinned 1,130-point P13a witness](https://raw.githubusercontent.com/daniel-munro/leaps-in-bounds/db893c84b03fd65683aff4cd0f414d1328922d63/certificates/kissing-number/kissing-number-13-lower-1130.txt). Run `python construct.py kissing-number-13-lower-1130.txt rebuilt.txt`. The script checks the hashes of both ends of the conversion and all 665,281 unordered pairs. Exactly 59,640 pairs attain the maximum inner product 968.
- With all 1,154 centers fixed, every vector that meets the 1,154 angular separation inequalities has squared norm at most 4711/4840. Hence no additional unit vector fits. Run `node saturation.cjs` to check the data and all 77,520 candidate bases using exact integer arithmetic. [Derivation](saturation.md).

- Fix only the 1,106 points comprising the central and adjacent layers and the two poles, and allow all the other centers to move anywhere. At most 48 more unit vectors fit. Every allowable vector lies in one of 48 open spherical caps of radius 30 degrees. The submitted construction attains the upper bound. Run `node core.cjs` to check the seven inequalities and their exact maximization. [Fixed-core proof](core.md).

- The 1,106-point core is collectively jammed up to rotation. All 48 other centers can move independently through an open 576-dimensional family. Every continuous rearrangement starting here keeps a congruent copy of the core, so the 48-point extension bound continues to apply. Run `node stress.cjs`, `python bar_rank.py` and `python mobility.py` for the integer certificates. [Rigidity and mobility proofs](rigidity.md).

A second rational witness uses only three nonzero coordinates per added center: (58s eᵢ + 6t eᵢ₊₁, 33t)/67 for the two independent signs. It has strictly positive separation slack on every pair involving an added point. Run `python sparse.py` for direct verification.

PackingStar reported a rational 1,146-point construction in the same dimension. The coordinates here are a rational modification of the 1,154-point Zinoviev–Ericson configuration. [PackingStar paper](https://arxiv.org/abs/2511.13391) · [Zinoviev and Ericson](https://www.mathnet.ru/eng/ppi457).

OpenAI Codex derived the rational rotation and the fixed-center saturation proof. Independent verification used the project’s unmodified integer witness checker and a separate exact subdivision covering all 4,096 sign choices.
