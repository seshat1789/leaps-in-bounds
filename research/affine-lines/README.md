# Reproducing the affine-line arrangement counts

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
