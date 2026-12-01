# Four real coordinate models for each rational parent

The four placements give lower bounds of **653,534,331**, **88,004,622,937**, **10,514,659,919,671** and **1,148,131,962,775,424** for 9, 10, 11 and 12 real affine lines respectively. The histogram records 45 counts for each of the 460,778 rational nine-point projective parents. The separate Perles and near-pencil terms are explained in the [earlier calculation](../affine_line_bounds/README.md).

## Reproduce the counts

Use Python 3.11 or later, Node.js and the .NET 8 SDK. Download the research fork with this folder and its siblings. Obtain the three original archives from the [realizable catalogue](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip), [nonrealizable dual catalogue](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) and [realization matrices](https://web.archive.org/web/20110722082205id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/realization93_mat.zip). Save the Python generator from [the exact revision of the eight-line certificate](https://github.com/seshat1789/leaps-in-bounds/blob/dfbc549246c221c3296a7f6d7e45b217901f5e58/certificates/affine-line-arrangements/affine-line-arrangements-8-lower-4132604.py) with its original LF line endings. Its SHA-256 is `f494da4742b13c8d5c4a0eceaae3caf21645d9cfd6d15780e20862c54ab865bb`.

From this directory run the following command. The first run derives all inputs. Later runs reuse the checked intermediate files in `cache`.

    python replay.py --positive r_n9r3.zip --negative n_n9r6.zip --matrices realization93_mat.zip --generator affine-line-arrangements-8-lower-4132604.py --cache cache

The two starting coordinate matrices agree on all 84 signed brackets of each parent. Each supplies a further matrix by moving up to three points while preserving every old determinant sign. The program writes paired.txt and extra.txt in catalogue order. Both are pinned by SHA-256. It sweeps every distinct projective secant of each realization. Exact rational cut parameters partition each secant into edges. Their adjacent faces and their endpoint vertices give all signed extensions away from the original nine labels. Each suffix is identified with its antipode. Output columns 1–15, 16–30 and 31–45 after the index record face, edge and vertex counts by the nonempty subset of models realizing that suffix.

For several new labels, take intersections separately for every subset of models. If such an intersection has c positive-dimensional strata and v vertices, the number of ordered r-tuples attainable within each of those models is the sum of choose(r,j)·(v)ⱼ·c^(r−j) over j. Distinct new labels may share an edge or face. They may occupy a vertex only once. For a uniform parent discard all-face tuples so that every retained extension contains a dependent triple. Inclusion–exclusion gives the union over the four individual models. Each tuple specifies distinct restrictions of the child to its individual new labels. Divide by the parent automorphism order and round up per parent. Forget the auxiliary labels apart from the horizon, then add the independently counted general-position and special cases. The program compares with the earlier construction for each parent before aggregation.

## Independent audit

The independent vertex-neighborhood implementation is CellUnion.cs. Compile it as a standalone console application with System.Numerics, then run its executable with the arguments below. It enumerates vertices and their local sectors. The primary implementation orders incidence changes along each secant. The complete sweeps agreed on all 20,735,010 counts. The SHA-256 of either histogram with LF line endings is `6a93429b77da10639a3a26168d7160a74308baf8eb4b35bbdfc6210bcbade401`.

    CellUnion cache/paired.txt cache/independent-histogram.txt 1 0 cache/extra.txt

For a slower exact Python spot check of every 4096th catalogue index, run the command below and compare the selected rows of either full histogram.

    python audit_replay.py cache/paired.txt sample.txt --stride 4096

The results include all realizable suffixes found across the four chosen matrices. Other realizations can contribute further suffixes. OpenAI Codex and GPT-6.2 Astra agents constructed and cross-checked this calculation.
