# Real and rational realizations of the dense ten-point incidence patterns

The input screen supplies 184 unoriented supports with no line of five points and total excess at least 12, where a line of size k contributes k-2. Of these, 94 survive the necessary nine-point deletion test. This folder classifies those 94. There are 70 supports with a real realization and 24 with none. The 118 abstract signed types divide into 50 rational, 41 real but necessarily irrational, and 27 nonrealizable. The 27 already belong to the historical obstruction collection.

## Replay

From a writable copy of this folder, install SymPy 1.14.0 into your Python environment and run:

    python -m pip install sympy==1.14.0
    python -B replay.py

The replay was tested with CPython 3.13.13 and Node.js 24.22.1. Node uses built-in modules only. After installing dependencies, no network is needed. Leave Python assertions enabled. Inputs default to the sibling census products ../inputs/shape-hex.txt and ../abstract/classes.jsonl when present, or the pinned standalone snapshots in inputs/. To override, use --shapes FILE and --abstract FILE. The command regenerates five outputs, tests the 91 real keys against the abstract universe and checks every output commitment. checksums.json and manifest.json hash text after converting CRLF to LF. The manifest covers every payload file and excludes itself.

Hex bit positions index triples in lexicographic order. Signed words use colexicographic triple order. An entry in points from solve.py lists integer polynomial coefficients in ascending order. Rebuild an open-family sample from its stored straightedge plan and rational parameter. summary.json gives counts of projective types, element-marking orbits and chamber orbits, in that order. all-real.jsonl also contains the projective key, signed word, field sample and every deletion isomorphic to the signed Perles configuration.

## Completeness of the charts

Choose four labelled points in general position as the standard projective frame. A point on two previously determined distinct lines is forced by their cross product. A point on one line through two previously determined distinct points U and V is U+tV after projective scaling. Its omitted parameter at infinity is V, which is already labelled, so it cannot occur in a simple realization. This applies separately to both free choices in the two-parameter chart. Over a rational realization, frame normalization, forced intersections and the recovered parameter all use rational field operations. Hence a mandatory irreducible nonlinear equation proves irrationality.

After each cross product, cancel any polynomial factor common to all its coordinates. This loses no realization of the target incidence data. A forced intersection of two distinct required lines is a nonzero vector, and a valid free point on a determined line is nonzero. A canceled factor vanishing at a candidate where the primitive coordinates extend is harmless: every accepted candidate must pass the full set of zero and nonzero determinant tests. 

In the one-parameter calculation the gcd of the required zero determinants lists every possible isolated solution. Factor over the rationals, remove factors forced to vanish in any required nonzero bracket, isolate every real root of each surviving factor, and compute every determinant sign exactly in that embedding. For the 11 open one-parameter families all required zeros vanish identically. Isolate the union of real roots of all required nonzero brackets, and evaluate a rational sample in every complementary interval. The excluded boundary points make an additional determinant zero. There is no missing irrational-only open cell. Of the 94 screened patterns, 58 have admissible isolated roots in this first calculation, 24 have no solution, and 11 are open families.

The final pattern 000000610221004802000808400000 needs two parameters in the selected construction. A required nonzero bracket excludes x=0, another excludes x=-1. One required zero then forces y=-1/(2x). Substitution into the other required zero gives the eliminant 8x^3+8x^2-1. Exact evaluation rejects the rational root -1/2. Both admissible conjugate roots (-1±sqrt(5))/4 have the requested support and yield the same signed projective class. special-result.json records the coordinate polynomials and the two words.

## Cubic example and attribution

For shape 004442201001004800000000020404, fix labels 1, 2, 4 and 6 as the coordinate frame. Take label 7 to be (0,1,t). In order, construct labels 9, 8, 5, 0 and 3 as intersections of these pairs of joins: (46,17), (29,16), (48,67), (25,14), (78,59). Finally require 3 to lie on 06. Factoring the required determinant and removing degeneracies leaves t^3 - t + 1. Neither rational-root candidate +1 or -1 is a root. Its discriminant is -23, so it has one real root. All coordinates and all 120 evaluated signs are in cubic-example.json. The signed deletion check is in all-real.jsonl. Since the configuration has a realization over a cubic field, a quadratic extension such as the Perles field cannot be forced by any deletion.

The computational approach follows projective-frame coordinatization of oriented matroids by Juergen Bokowski and Bernd Sturmfels, [On the coordinatization of oriented matroids](https://doi.org/10.1007/BF02187702), and the algebraic realization-space methods of Bernd Sturmfels, [Computational algebraic geometry of projective configurations](https://doi.org/10.1016/S0747-7171(08)80121-6). Micha Perles' nine-point irrational configuration and its minimality are discussed by Jozsef Solymosi in [On Perles' Configuration](https://doi.org/10.1137/24M1686851). The nine-point deletion catalog is due to Komei Fukuda, Hiroyuki Miyata and Sonoko Moriyama, [Complete enumeration of small realizable oriented matroids](https://arxiv.org/abs/1204.0645). The cubic example serves as an explicit arithmetic certificate for this census.
