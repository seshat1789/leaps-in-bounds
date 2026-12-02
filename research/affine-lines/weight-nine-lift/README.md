# Lower bounds after the complete weight-nine census

The [incidence-weight lift](../incidence-weight-lift) uses the verified field classes of weights nine, ten and eleven. The prior higher-weight field audit and the existing lower-bound data enter in the same way as in that package. The three classified streams cover disjoint sectors.

| Number of affine lines | Real lower bound | Rational lower bound |
|---:|---:|---:|
| 9 | 896,017,427 | 896,015,549 |
| 10 | 236,304,798,607 | 236,304,300,922 |
| 11 | 87,710,034,749,141 | 87,709,908,986,832 |
| 12 | 40,259,798,159,153,598 | 40,259,759,662,564,666 |

For ten spanning affine points the real lower bound is 3,723,245,226 and the rational lower bound is 3,723,238,877. The exact difference of 6,349 comes from the full field classification. For nine affine lines the corresponding difference is 1,878. [Field difference](../rational-density)

Run the [weight-nine abstract census](../weight-nine-census) with its historical input and the [weight-nine field checker](../weight-nine-fields) with the optional `--output` flag. Add this resulting signed JSONL file to the two earlier weight-ten and weight-eleven files. Copy `paths.example.json` to a working file and set its paths relative to that file. Then run the unchanged lift with the independent check enabled.

    python ../incidence-weight-lift/replay.py /path/to/paths.json /path/to/output --independent

The endpoint values and SHA-256 digests of the mass tables are in `reference.json`. The output checks all 150 disjoint transfer bins. OpenAI Codex with GPT-6.2 Astra researchers prepared and replayed the calculation.
