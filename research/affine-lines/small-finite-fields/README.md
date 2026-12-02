# Ten-point simple rank-three matroids over GF(3), GF(4), GF(5) and GF(7)

| Field | Matroid isomorphism classes | Projective linear orbits | Ten-point subsets |
|---|---:|---:|---:|
| GF(3) | 2 | 2 | 286 |
| GF(4) | 18 | 19 | 352,716 |
| GF(5) | 168 | 174 | 44,352,165 |
| GF(7) | 3,121 | 8,079 | 43,183,019,880 |

The GF(5) total of 168 was reported by A. Betten, R. J. Kingan and S. R. Kingan in 2007. This replay supplies one matrix for each zero-based MMIB catalogue index, its number of projective linear orbits and the total number of labelled-ambient subsets realizing it. Matroid isomorphism forgets coordinates. [Betten, Kingan and Kingan, *A note on GF(5)-representable matroids*](https://match.pmf.kg.ac.rs/electronic_versions/Match58/n2/match58n2_511-521.pdf) · [Matsumoto et al., catalogue](https://doi.org/10.1007/s00454-011-9388-y)

Use Python 3.10+ and NetworkX (tested with 3.7), with the original compressed r03n10.txt.xz from the matroid_database/_all package data. The SHA-256 of the catalogue is checked by the program.

    python replay.py PATH/r03n10.txt.xz reproduced.json
    python compare.py reproduced.json PATH/characteristics/proofs.json.xz

Compare the generated file with reference.json. The GF(4) codes 0,1,2,3 stand for 0,1,u,1+u, where u satisfies u²+u+1=0. In each record the list of ten integer triples is in original catalogue label order. Each witness is checked by all 120 determinant tests. The optional second command compares the actual fields against the independent 230-row characteristic-set certificate. The small fields represent two, seven and three of the noncomplex matroids respectively. Larger finite extensions may realize additional types.

Every simple realization is a subset of PG(2,q). For each candidate containing the coordinate frame, the program visits each of its ordered frames and sends it to the coordinate frame. The projective linear group acts simply transitively on ordered frames: three frame vectors form a basis, and diagonal rescaling makes all three coordinates of the fourth one. The determinant ratios in image() implement this normalization. Visiting every ordering thus yields precisely the members of the orbit that contain the coordinate frame. The replay verifies that successive normalized orbits are disjoint and exhaust all choices of six additional points.

If a normalized orbit has B subsets and each subset contains F ordered frames, its unrestricted orbit has size B times the projective group order divided by F. Summing these integer counts gives exactly the binomial coefficient counting all ten-subsets of the full plane. Thus the completeness control includes any putative subset without a frame. Finally the checker matches the zero triples to the catalogue by bipartite graph isomorphism, using separate vertex classes for points and dependent triples.

OpenAI Codex with GPT-6.2 Astra researchers prepared the coordinate witnesses and enumeration replay.
## GF(7) extension

Over GF(7) the replay finds 3,121 matroid isomorphism classes in 8,079 projective linear orbits. The 22,957,480 normalized ten-subsets account for all 43,183,019,880 ten-subsets in PG(2,7). Every orbit representative was matched to exactly one catalogue row and all relabelled determinants were checked. None belongs to the 230 matroids excluded over the complex numbers.

Compile PlaneSeven.cs using a standard C# compiler, then pass the single output filename. The implementation uses a dense array indexed by the combinatorial number system to store normalized six-subsets; the projective orbit argument and normalization agree with the smaller-field replay. The Python step uses the original catalogue and the generated orbit stream. With Mono, for example:

    mcs -optimize+ -out:PlaneSeven.exe PlaneSeven.cs
    mono PlaneSeven.exe orbits-seven.txt
    python classify_seven.py PATH/r03n10.txt.xz orbits-seven.txt reproduced-seven.json

On Windows the tested compiler is the .NET Framework 4.0 C# compiler with /optimize+. Run the compiled executable directly. The reference-seven.json.xz file contains sorted MMIB indices, their integer matrices in GF(7), projective-orbit counts and subset multiplicities. Decompress and compare the resulting JSON. The coordinate witnesses per MMIB index may use different labels under graph isomorphisms when the NetworkX version changes; every such permutation is separately checked.

