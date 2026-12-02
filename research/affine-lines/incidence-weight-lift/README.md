# Real and rational affine arrangement bounds from incidence weights

The bounds count affine types up to combinatorial equivalence, including parallelism and multiple intersections. The horizon is distinguished. The planar point counts distinguish affine chambers up to the signed projective group.

| Affine lines | Real lower | Rational lower | Rational upper |
|---:|---:|---:|---:|
| 9 | 895,542,971 | 895,541,093 | 946,106,586 |
| 10 | 236,131,419,677 | 236,130,921,992 | 5,569,943,666,543 |
| 11 | 87,653,163,156,382 | 87,653,037,394,073 | 133,705,301,184,896,049 |
| 12 | 40,238,530,024,696,638 | 40,238,491,528,107,706 | 31,769,541,334,174,212,054,691 |

For ten planar points the real lower bound is 3,721,516,597. The rational interval is [3,721,510,248, 3,924,153,942]. The real upper bound used here is 3,924,160,291.

## Inputs and replay

Use Python 3.11+ and Node.js. The runtime dependencies are the existing research packages and their locally reproduced output files. Set the paths in a copy of paths.example.json. Each path resolves from the directory containing that configuration. For each of weight ten and weight eleven, run the field package on its signed abstract catalogue with its optional classified JSONL output enabled. The replay verifies each complete field partition's sorted signed-key, projective-group, markings, chambers and chamber-orbits digest against its published reference. It derives incidence shapes from the signed representatives themselves. The base cache is the output of the four-triple-lift replay, including its 4,905-shape updated-masses.tsv and matching transfer.sqlite. The remarking blocks are the completed rational four-model sweep. Use locally generated transfer caches, whose payloads are Python pickles.

    python -B replay.py paths.json writable-output --independent

Compare writable-output/reference.json with reference.json. The two TSV files are independently hashed, LF-normalized per-field mass tables. Cold rebuilding from the published prior transfer adds 36 previously absent positive shapes. A later complete sector can be added as another pair of classified JSONL and matching field reference files; use a fresh output directory when changing the sectors. The example paths are placeholders for the source and build locations chosen by the reader.

## Counting by incidence and field

Each projective type of signed group order g has mass 1/g. We replace masses inside the exact unsigned ten-point incidence shape, summing over all the signed real or rational types certified there. Shapes in the weight-ten and weight-eleven censuses are disjoint. The dense-field census supplies all 91 short-flat real types at weight at least twelve. The separate complete long-flat census already covers the other three real types in that weight range. Historical pre-field masses were witnessed by rational coordinates except for types with the Perles deletion. For the rational run we first deduct at most the entire enumerated Perles mass of each old shape, truncating at zero. Each exact replacement checks that its mass dominates this starting value.

For nine lines we count general position, the all-parallel arrangement, long flats and nonuniform short flats separately. Long flats contribute exactly 3,280,299 real markings and 3,280,271 rational markings. The near-pencil is already included there. Short-flat classes in a classified sector use actual signed label orbits. For a remaining shape of certified mass M, each abstract incidence vertex orbit of size a contributes at least ceil(aM) horizon orbits. Previously completed sparse sectors retain their certified signed counts. The resulting disjoint totals are 895,542,331 and 895,540,453. A second calculation from purely rational four-model observations gives another 640 in each field. It takes the maximum of the two lower bounds only inside the same pair consisting of the sorted zero-triple-degree profile and the horizon's degree. For profiles with a previously certified inseparable whole-profile total, the code simply retains that total and its disjoint companion shapes.

For ten planar points the old disjoint flat-size profile buckets of weights 10, 11 and at least 12 contributed respectively 1,208,533, 70,764 and 1,687 chamber orbits. Their exact real replacements are 1,451,205, 89,479 and 2,398. Their rational replacements are 1,450,030, 85,500 and 1,203. The disconnected near-pencil contributes its single order type outside these buckets. The lower-weight rationality argument and uniform controls justify retaining the older contributions below weight ten in both fields.

For more labels, we use the published incidence-transfer and isolate refinements separately in each field. The geometric construction uses intersections and open subsets on lines or in the plane. Starting with rational coefficients, a rational point exists in every such open cell; joins and intersections preserve rationality. Uniform real configurations also admit rational perturbations. For a third transfer, start from the 198 certified real types requiring irrational coordinates. The property persists on adjoining labels because deleting them recovers the original signed configuration. The restricted transfer omits every uniform and all-parallel contribution. Its resulting guaranteed irrational counts are 497,685, 125,762,309 and 38,496,588,932 for ten through twelve lines. Subtract these lower bounds from the respective certified real upper bounds to bound the rational populations above. Real lower bounds can also use the sum of disjoint rational and irrational lower bounds; for twelve lines this gains one. The independent integer-scaled subset calculation checks every isolate and horizon bucket for all three transfers.

The ten-point field counts give 1,878 inherently irrational horizon markings and 6,349 inherently irrational chamber orbits. Subtracting these from the respective real upper bounds gives the nine-line and ten-point rational ceilings in this note. With the accompanying rational-density theorem for incidence weight at most nine, these are also the exact differences between the real and rational populations.
