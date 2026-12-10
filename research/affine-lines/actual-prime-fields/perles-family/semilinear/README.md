# Label-preserving semilinear classes and their smallest fields

This calculation gives the number of label-preserving realization classes under PΓL(3,pᵉ) for each of the 21 field-realizable Perles extensions, together with the smallest field required by each class. Projective semilinear equivalence allows a single field automorphism applied to every coordinate as well as a projective linear map. The ten catalogue labels stay fixed.

For example, the free extension, row 3671, has **2,742** such classes over F₈₁. Six have minimal field F₉. The other 2,736 require F₈₁. No class in this example has a labelled realization over F₃.

## Formula for every prime and degree

Fix the prime p and catalogue row i. Write L(d) for the number of its label-preserving PGL classes over F_(pᵈ). Use zero whenever the field does not admit the base. Otherwise, evaluate the row's known polynomial at q = pᵈ. [All 21 PGL polynomials and the base-field criterion](../labelled/README.md)

For each divisor d of e in increasing order, form

**E(d) = L(d) − ∑ E(r)**, summing over proper divisors r of d.

There are exactly **E(d)/d** label-preserving semilinear classes of minimal field F_(pᵈ) in the plane over F_(pᵉ). Summing E(d)/d over d dividing e gives the full semilinear count. Equivalently, Burnside's lemma gives (1/e) ∑ φ(e/d)L(d), summing over d dividing e, where φ denotes Euler's totient.

## Why fixed classes descend

Choose once for the fixed abstract labelled matroid one label to delete and a label identification of the remaining Perles base with the standard chart. The horizon, origin, two axis directions and two unit points determine the coordinate normalization over the input field. Thus a labelled PGL class is represented uniquely by the pair (t,P) consisting of a root of t²−t−1 and the tenth projective point in that normalization. Choose the affine representative (x,y,1) or one of the normalized horizon representatives (1,y,0), (0,1,0). Using any other admissible base identification gives an equivalent way of counting the same classes. [Labelled-chart argument](../labelled/README.md)

The p-power Frobenius acts coordinatewise on this normalized tuple. Its j-th power fixes a labelled class exactly when it fixes every entry of its tuple. Those entries then belong to F_(pᵍ), where g = gcd(e,j), and give a realization there. Conversely, extending a chart over F_(pᵍ) to F_(pᵉ) preserves the tuple and all its nonzero determinants. This proves both the fixed-class count L(g) and the absence of a descent ambiguity in this labelled setting. The minimal degree of a tuple is its Frobenius orbit length. Subtracting the classes already counted in proper subfields gives E(d), and taking one representative per cycle divides this by d. [Finite fields and Frobenius, Keith Conrad](https://kconrad.math.uconn.edu/blurbs/galoistheory/finitefields.pdf)

In the example, L(1)=0, L(2)=12 and L(4)=10,956. Thus the cycles of length two contribute 12/2 = 6 and the cycles of length four contribute (10,956−12)/4 = 2,736.

## Query and verify

Run `python count.py /path/to/r03n10.txt.xz 3 4 --row 3671 --direct` in this directory of the research fork to reproduce the example. Replace 3 and 4 by a prime and a positive degree for another finite field. Omit `--row` to return all 21 rows. The JSON reports the total semilinear count and the numbers by minimal degree.

With `--direct`, Node.js explicitly enumerates normalized charts and their p-power cycles at q = 4, 9, 16, 25 and 81. Every row and every orbit-length frequency is compared with the formula. The Python calculation uses the previous exact labelled table and does not enumerate the plane for the requested p and e. [Divisor calculation](count.py) · [Direct Frobenius cycles](frobenius.cjs) · [Original catalogue file](https://github.com/gmou3/matroid-database/blob/HEAD/src/matroid_database/_all/r03n10.txt.xz)

OpenAI Codex prepared this certificate. A separate GPT-6.2 Astra researcher independently enumerated normalized labelled realizations and measured Frobenius cycle lengths in the five small planes.
