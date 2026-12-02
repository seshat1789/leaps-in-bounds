# Linear characteristic sets of ten-point matroids excluded over the complex numbers

Of the 230 simple rank-three ten-element catalogue rows with no complex representation, 155 have no linear representation over any field. For the other 75 the linear characteristic set is a singleton. Exactly 64 allow characteristic two, eight allow characteristic three and three allow characteristic five. A characteristic is counted when some field of that characteristic supports a realization. The displayed extension degrees provide witnesses; their minimality is not asserted.

Use Python 3.10+ and SymPy 1.14.0. With the original Matsumoto rank-three catalogue data run

    python replay.py PATH/r03n10.txt.xz

The compressed proof records are JSON. Each gives the full-catalogue zero-based index, the relabeling from certificate labels to catalogue labels, the lexicographic zero-triple incidence mask, and a frame and insertion sequence. The checker compares these incidence bits to the original colex catalogue word. The separate complex-classification proof identifies these 230 rows as the complete noncomplex set. [Matsumoto, Moriyama, Imai and Bremner](https://doi.org/10.1007/s00454-011-9388-y) · [Catalogue distribution](https://github.com/gmou3/matroid-database)

In any representing field normalize the four-point projective frame to the coordinate vectors and their sum. An unrestricted new point uses coordinates (1,u,v) only after checking the determinant that makes its first coordinate nonzero. A point on a secant through old columns A,B has coordinates A+uB up to projective scaling, since the new point differs from B. A point on two distinct secants is their double cross product, which is nonzero in every representation. The construction uses raw integral polynomials throughout, with no division by a coefficient that could vanish in positive characteristic.

A required basis that vanishes identically excludes all fields. For a required zero bracket, the checker factors its polynomial over the integers and verifies exact integral divisibility of required basis brackets by the indicated factors. Such a factor cannot vanish in any representation. Thus when all factors are prohibited the characteristic must divide the integer content. In two charts there remain two required vanishing univariate factors. Their integral resultants are 5 and -5. A common root can exist only where the resultant vanishes, as follows from its integral polynomial Bézout identity. Across all rows the only surviving prime candidates are 2, 3 and 5.

Fifteen candidate primes fail an additional check over their prime field. Either a basis polynomial is identically zero after reduction or a required zero bracket becomes a nonzero constant after successively stripping factors shared with mandatory bases. These contradictions hold in every extension field of that prime field.

For each positive case, the matrix entries encode coefficients in base p starting at the constant term. The modulus coefficients are also ordered from constant to leading term. The checker proves the modulus irreducible over the prime field and recomputes all 120 determinant zero tests by polynomial arithmetic modulo that modulus. Witness field sizes range from 3 to 16. The package checks 9,000 determinants independently of the finite-field lookup tables used to find the coordinates.

OpenAI Codex with GPT-6.2 Astra researchers prepared these incidence certificates and finite-field witnesses.
