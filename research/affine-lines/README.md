# Reproducing the affine-line arrangement counts

## Results and verification

| Question | Result | Reproduction package |
|---|---|---|
| How many types of eight real affine lines are there? | 4,132,609, including exactly 4,132,604 realizable with integer coefficients | [Eight-line chart generator](#eight-line-archives-and-replay) |
| How many abstract order types are there on ten planar points, allowing collinear triples? | 3,941,113,122 | [Enumeration, proof and independent signed audit](ten-point-order-types) |
| How many of those ten-point types admit real coordinates? | Between 3,731,268,840 and 3,924,160,291 | [Main realizability calculation](real-order-types) · [Three-support refinement](three-support-lift) |
| How many types of nine real affine lines are there? | Between 898,153,480 and 946,108,464 | [Lower bounds and extension to twelve lines](four-triple-lift) · [Upper bound](ten-point-specializations) · [Three-support refinement](three-support-lift) |
| Which ten-point types with many incidences can be drawn over the rationals? | For total incidence weight at least 12, 52 of 123 projective types are rational, 42 require irrational coordinates, and 29 are nonrealizable | [Complete field classification and cubic example](dense-fields) |
| How many ten-point projective types have incidence weight ten or eleven? | 45,106 at weight ten and 3,212 at weight eleven | [Enumeration and independent all-deletion count](incidence-weight-census) |
| Which of the 3,212 weight-eleven types are realizable? | 2,600 admit rational coordinates, 119 are real and necessarily irrational, and 493 are nonrealizable | [Coordinates, arithmetic obstructions and replay](weight-eleven-fields) |
| Which of the 45,106 weight-ten types are realizable? | 41,687 admit rational coordinates, 37 are real and necessarily irrational, and 3,382 are nonrealizable | [Integer matrices and field replay](weight-ten-fields) |
| How many real ten-point types require irrational coordinates? | Exactly 198 projective types, giving 6,349 affine point order types or 1,878 arrangements of nine affine lines | [Rational approximation theorem and field-gap arithmetic](rational-density) |
| What coordinate fields do ten-point order types require? | Every real type has a model of degree at most three. Exactly 6,038 affine order types have minimum degree two, and 311 have minimum degree three. | [Minimum coordinate degree and exact models](minimum-coordinate-degree) |
| Which weight-nine projective types are realizable? | 346,514 have explicit integer realizations and 13,455 are nonrealizable | [Signed census](weight-nine-census) · [Integer coordinates and verification](weight-nine-fields) |
| How many types of ten, eleven or twelve real affine lines can there be? | At most 568,332,005,689, 6,081,995,082,275,802 and 1,184,208,813,531,871,183,724, respectively | [Symmetry and projective-frame argument](symmetry-upper) · [Secant counts and independent controls](pair-history-upper) |
| Which weight-eight projective types are realizable? | 1,762,634 have integer coordinates and 35,776 are nonrealizable | [Signed census](weight-eight-census) · [Integer coordinates](weight-eight-fields) · [Bounds from weights eight and nine](low-weight-lift) |
| Which ten-point incidence patterns have realizations over a given field? | Among 5,249 simple rank-three matroids, 4,897 have rational, 4,942 real, 5,019 complex and 5,094 some-field realizations. Exactly 155 have no linear representation over any field. | [Catalogue by original index, witnesses and excluded minors](unsigned-fields) |
| How many real signed types have two disjoint four-point lines with no longer line? | 55,795 rational and 69 nonrealizable | [Three-line covers, models and inequalities](three-line-supports) |
| Which characteristics admit a realization of each ten-point incidence pattern? | 4,442 patterns in characteristic 2, 4,937 in characteristic 3, 5,003 in characteristic 5, and 5,019 in every prime characteristic from 7 onward | [All characteristic sets](field-characteristics) · [Actual finite fields](small-finite-fields) · [All rank-three matroids including loops and parallels](unsigned-all-rank-three) |
| When can a complex-only or necessarily cubic ten-point pattern be drawn over the prime field itself? | Exact tests for 87 incidence patterns at every prime, with independently checked small-prime exceptions | [Per-pattern decision rules, witnesses and exceptions](actual-prime-fields) |

Point order types here have distinct, spanning points and identify relabelings and reflections. A marked projective line specifies a horizon in the affine line count. A projective chamber specifies an acyclic point order type. The original classification of projective types on nine points is due to Fukuda, Miyata and Moriyama. The nine-point order-type replay reproduces their published 15,287,993 realizable types. [Published classification](https://arxiv.org/abs/1204.0645) · [Nine-point control](nine-point-order-types)

The upstream notes submission keeps the mathematical summary in one file. Separate submissions provide generators for the project's certificate checker. The note, source code, and checks describe the evidence for each result. Independent mathematical review of the ten-point results is welcome. [Notes PR](https://github.com/daniel-munro/leaps-in-bounds/pull/168) · [Eight-line generator](https://github.com/daniel-munro/leaps-in-bounds/pull/184) · [Nine-line generator](https://github.com/daniel-munro/leaps-in-bounds/pull/186)

## Eight-line archives and replay

The scripts here accompany the [eight-line classification and bounds for nine to twelve real lines](https://github.com/daniel-munro/leaps-in-bounds/pull/168). The inputs are the original archives of Fukuda, Miyata and Moriyama. Keep the downloaded ZIP files intact. The scripts verify their SHA-256 checksums. [Classification paper](https://arxiv.org/abs/1204.0645)

- Download the [nonrealizable duals](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip), [realizable sign catalog](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) and [realization matrices](https://web.archive.org/web/20110722082205id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/realization93_mat.zip).
- From this directory, check the eight-line classification and optionally write the rational charts with Python 3.11 or later.

```sh
python count_affine_eight.py n_n9r6.zip r_n9r3.zip
python emit_rational_eight_line_charts.py realization93_mat.zip --digest-only
python emit_rational_eight_line_charts.py realization93_mat.zip --output rational-eight-lines.txt
```

The emitter produces 4,147,003 rows, including equivalent choices of the line at infinity. The LF-terminated file has 374,662,071 bytes and SHA-256 `b37af3b619e1f5af6fe7f9f04af17759d5c73270033b26ba281774d342c3f141`. In a Leaps in Bounds checkout containing the [merged checker](https://github.com/daniel-munro/leaps-in-bounds/pull/172), the following POSIX shell command checks the rows. Supply the actual path to the emitted file.

```sh
PYTHONPATH=scripts python -c 'import sys; from certificates.streaming import count_distinct, map_batches; from certificates.families.line_arrangement import type_digests; print(count_distinct(map_batches(type_digests, sys.stdin, 256, 8, False)))' < rational-eight-lines.txt
```

The expected result is `(4147003, 4132604)`. For the bounds on nine to twelve lines, follow the [placement-count instructions](affine_line_bounds/README.md).

The five irrational affine charts can be checked directly from the [Perles incidence calculation](perles-charts.md).

OpenAI Codex with GPT-6.2 Astra researchers prepared the scripts. The cited authors supplied the projective classification and realizations.
