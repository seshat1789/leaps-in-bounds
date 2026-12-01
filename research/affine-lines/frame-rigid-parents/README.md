# Nine-point parents forced by frame and line intersections

Input is the SHA-pinned LF-normalized original FMM realizable rank-three catalogue of 460,779 chirotopes. Obtain positive-parents.txt from the [nine-point archive replay](../order-type-identity). Run these commands from this directory. The nonreal signed stream comes from the [specialization export](../ten-point-specializations).

    python screen.py positive-parents.txt
    node compare.cjs
    node historic.cjs nonreal-words.txt

The zero brackets give the label sets of the multiple lines. A new point constructed as the intersection of two known lines needs two distinct zero triples with that point as its latest label. Five new points therefore require at least ten vanishing triples and five labels on at least two multiple lines. After these necessary filters the screen tries every four-label projective frame. Known labels grow monotonically, so any available forced point can be taken without losing a successful continuation. Supporting lines are recorded by distinct complete label sets. The frame maps to the coordinate triangle and unit point, and each intersection then uses two exact cross products. A final sign-reorientation search verifies every original bracket, giving a unique projective realization with rational coordinates for each successful parent.

Every simple one-element geometric extension belongs to a face, edge or nonoriginal vertex of the projective arrangement of all old secants. The exact cell code emits the bracket signs of all these strata. We compare this set with the exhaustive abstract one-element extension enumeration, using all ten contraction checks and the rank-three support test. A missing suffix is impossible because the old realization is unique. The 112 missing normalized suffixes reduce to 29 unmarked projective types with 275 label marks. All 29 have identical signed projective canonical keys and marking counts in the historical exclusion stream, giving zero additional exclusions. This covers parents admitting the specified frame construction; uniqueness by other mechanisms is outside this screen.

Inputs and implementations are credited to the FMM classification and the companion exact projective-census/strata packages in this workspace. The replay and report were produced with OpenAI Codex.

The independent full signed comparison found the same 29 historical exclusions, with 275 marking orbits and 896 chamber orbits. Run `node check-overlap/join.cjs nonreal-words.txt impossible.jsonl` for the two canonicalizers. Compile `../perles-extensions/abstract/Independent.cs` and run the resulting program on `check-overlap/chamber-control.txt` for the signed-circuit check. [Fukuda, Miyata and Moriyama](https://arxiv.org/abs/1204.0645)
