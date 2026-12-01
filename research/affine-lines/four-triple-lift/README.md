# Additional zero-triple strata and isolate-refined higher-line bounds

This companion calculation replaces the previous four-zero sector by the complete real census, adds the two certified (4,3) and two (4,4) strata, and refines the higher-line constructions according to the final horizon and the number of isolated labels. It concerns realizable real affine types with a distinguished horizon. The previous frozen lift is an external replay dependency.

| Affine lines | Certified lower bound |
|---:|---:|
| 9 | 895,468,544 |
| 10 | 236,108,035,455 |
| 11 | 87,646,383,857,834 |
| 12 | 40,236,235,974,394,671 |

## Reproduction

Run the preceding lift first to obtain its frozen 4,905-shape updated-masses.tsv file (SHA-256 5e9aadd06e5d73ebdc8d74c5fdc203fb622b997c43d3d9573ace9d40c76377c9), and run the following in this folder:

    python replay.py --previous /path/to/previous-lift --previous-table /path/to/previous-output/updated-masses.tsv --cache /path/to/scratch

An empty scratch directory rebuilds the integer incidence transfer from the previous package. An existing locally generated transfer cache from that same pinned geometry can be reused. For the independent nine-line subtractions, optionally add `--remark-cache /path/to/complete-remark-cache` to rederive all the baseline degree observations. No network is needed with those local inputs. Python 3.11 or later suffices.

The independent higher-line arithmetic uses an explicit subset enumeration and a common integer scale. Run:

    python audit_isolate.py /path/to/scratch /path/to/scratch/updated-masses.tsv /path/to/scratch/result.json
    python check_isolates.py
    python eight_three.py

The source-receipt comparison accepts the complete census, geometry coverage, and the three smaller family receipts as downloaded files. It checks each file's raw SHA-256 against the historical receipt and its LF publication copy. Only CRLF-to-LF conversion distinguishes those copies. The geometry receipt's embedded catalogue digest always refers to the historical bytes.

    python check_sources.py --catalogue /path/to/census/complete.json --geometry /path/to/geometry/coverage.json --four-three /path/to/four-three/reference.json --double-four /path/to/double-four/reference.json --four-collinear /path/to/four-collinear/mass-reference.json

The second command checks the edge/vertex formulas directly against all projective secants and vertices of 20 integer configurations, including the case of 11 old isolated labels. The final command verifies the short (8_3) incidence classification used to exclude a competing real degree bucket.

## Source and disjointness

The [degree-profile proof](degree-proof.md) gives the complete sector replacement, including an elementary real-coordinate obstruction for the only possible competing (8_3) incidence structure. The [isolate-stratified proof](isolate-proof.md) supplies the direct and re-marked bounds, the forgetting multiplicities, and the certified final bucket maxima.

Source hashes accompany the exact marking and projective signed-group data. Each connected shape receives its certified reciprocal mass Σ_G count(G)/|G|. The 14 four-triple signed catalogues are accepted only after the independent complete integer geometry receipt covers every eligible type of every shape, with zero unresolved and the exact marked totals, joined by the source hash. The four-collinear shape and centered-four-triple shape were already present in the previous nine-line bound and are accounted for in the subtraction. The two (4,3) and the two (4,4) shapes have different positive degree profiles. A flat containing five labels already has ten zero triples and cannot intersect any of these sectors.

Original computation and independent checks by OpenAI Codex with GPT-6.2 Astra researchers.
