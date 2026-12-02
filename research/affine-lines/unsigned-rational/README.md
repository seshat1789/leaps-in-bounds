# Integer realizations of 4,897 simple rank-three matroids on ten elements

Each line of matrices.txt.xz contains the zero-based row index in the full Matsumoto catalogue, followed by 30 integers. Consecutive triples are homogeneous projective point coordinates in catalogue label order, from 0 to 9. The 4,897 distinct catalogue rows have integer realizations, including the nine-collinear near-pencil in row 9950. The associated completeness result uses the separate nonrealizability and necessary-field proofs for the other catalogue rows.

Obtain the original compressed rank-three, ten-element catalogue, named r03n10.txt.xz in the matroid_database/_all package data. The reference pins its compressed SHA-256. Matsumoto, Moriyama, Imai and Bremner enumerated the underlying matroids; use their original zero-based row indices even for rows following nonsimple matroids. [Enumeration paper](https://doi.org/10.1007/s00454-011-9388-y) · [Catalogue distribution](https://github.com/gmou3/matroid-database)

Run with Python 3.10 or later using only the standard library.

    python verify.py PATH/r03n10.txt.xz

The checker evaluates every one of the 120 three-column determinants for each row and checks its zero/nonzero value against the original colex catalogue word. It verifies every pair of labels extends to a basis. For 4,795 rows the coordinates were constructed by removing points on at most two prescribed lines, then reinserting them freely, along one line, or at the intersection of two lines. Another 91 records came from fixing a projective frame and successively constructing points. One uniform matroid uses points on a parabola. Nine rows reuse independently checked rational matrices from the weight-ten, weight-eleven and dense signed realization computations after an incidence-preserving relabeling. The final row uses nine explicit points on a line and one point off it.

OpenAI Codex with GPT-6.2 Astra researchers prepared and checked the realization table.
