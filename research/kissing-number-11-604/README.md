# The 604-point configuration in dimension 11

The construction of Bianchi, Kwon, Pappu and Zou has a spherical covering radius of **arccos(1/√3)**. It has exactly 64 deepest directions, with 51 nearest centers apiece. A new kissing point would require at least 60° of clearance. These results concern this fixed configuration. [Original paper, Appendix B](https://arxiv.org/abs/2606.10402) · [Proof of the covering radius](saturation/analytic/sharp.md)

The independently reconstructed unit vectors have entries in ℚ(√2). All 182,106 pairwise inner products are at most 1/2, with equality for 19,704 pairs. Three disjoint triangle decompositions of the complete four-partite graph with two vertices per part specify the omitted support layers in Appendix B. All 48 ordered choices are equivalent by a permutation of the first eight coordinates.

## Reproduce the results

Run the following from the directory containing this README. The Python scripts use the standard library. The JavaScript verifier uses Node.js built-in modules.

```sh
python independent/reconstruct.py
python independent/orbit.py
python generate.py regenerated --compare source/einstein604-d11-N604.json
node saturation/analytic/sharp.cjs
python saturation/holes/audit-chambers.py
python saturation/verify_branches.py saturation/branches-750.json.gz
```

The first three commands generate the 604 vectors from a triangle exact cover, check their Gram matrix, classify the support choices and regenerate the Lean data module. The exact coordinates used for cross-checking and their MIT license are included under `source/`. To check the set equality with the authors' independently archived coordinates, download their solution and run `python official_equivalence.py downloaded-solution.json`. Both source-file checks verify the SHA-256 digest before comparing coordinates. [Karl Baker's data](https://github.com/karlbaker75/kissing-number-k11-604-exact-certificate/tree/f5f0f3d525b43bd3e74d2905abafea2116c7dae7) · [EinsteinArena authors' archived solution](https://github.com/togethercomputer/EinsteinArena-new-SOTA/blob/c388c6f7408c886311940896713339a1a70c2394/kissing-number/solutions/solution_n%3D604_d%3D11.json)

The Node.js proof checks 40,320 head-coordinate orderings and bounds the squared norm on 12 rational polytopes. The independent Python audit enumerates their vertices with a different starting simplex, cut order and edge test. Both reach the same 64 extremizers. The final Python command checks a separate argument that uses interval bounds in the original coordinates and a local inequality near each deepest direction. Its 6,485 strict leaves and 12 corner leaves cover the entire search domain. [Vertex proof](saturation/analytic/sharp.md) · [Interval proof](saturation/boxes.md)

OpenAI Codex wrote the reconstruction, covering-radius proofs and project-native Lean certificate. The 604-point construction is due to the authors of the paper. Karl Baker published a prior exact reconstruction, and Alexander Ross Cohen published a prior Lean verification of the lower bound. [Cohen's Lean certificate](https://doi.org/10.5281/zenodo.24724778)
