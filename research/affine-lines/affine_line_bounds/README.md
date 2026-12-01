# Bounds for unrestricted real affine line arrangements

Run from this directory with Python 3.10 or later and Node.js. The fourth argument is a writable cache directory. Each archive and intermediate is checked by SHA-256. A fresh run builds the intermediate files directly from the three archives.

    python nine_lines.py r_n9r3.zip n_n9r6.zip realization93_mat.zip cache

Inputs come from the [Fukuda, Miyata and Moriyama classification](https://arxiv.org/abs/1204.0645) through [Miyata's archived catalogue](https://web.archive.org/web/20220000000000/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/). The negative archive is in dual rank six. The program complements the bases and applies the shuffle parity before testing projective relabelings. The matrix pass checks all 84 determinant signs per record. For the unique irrational parent, archive matrix 456390, it uses exact arithmetic in the quadratic field with square root of five.

Each positive row gives three counts after perturbing movable secants. The first counts available strata, including vertices outside the nine old labels. The second adds original multiway vertices whose incident secant sets disappeared in the perturbation. The third counts only the available vertices of the perturbed arrangement. The single-placement bound uses the second count. For multiple ordered placements, vertices are usable once each and positive-dimensional strata admit arbitrarily many distinct positions. The calculation removes potentially uniform placements before adding a separate general-position bound. The upper bounds for 10 through 12 lines use the triangular-face encoding.

| Affine lines | Lower bound | Upper bound |
|---:|---:|---:|
| 9 | 465,102,958 | 950,301,931 |
| 10 | 49,583,779,910 | 1,122,575,390,115,353,816 |
| 11 | 5,016,922,446,176 | 76,516,031,474,489,603,802,000 |
| 12 | 485,902,308,990,568 | 5,214,102,492,338,210,846,195,161,056 |
