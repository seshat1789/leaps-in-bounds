# Exact abstract counts with up to three collinear triples

Complete nine affine pseudolines by adjoining the horizon, then dualize. Count the subsets of three of the resulting ten projective points that lie on a line. Zero, one, two and three such triples give respectively **3,113,660**, **24,391,578**, **83,384,082** and **163,559,656** marked abstract types. A flat of size four already accounts for four collinear triples. Thus these four strata consist entirely of simple or triple incidences. The eight-line controls are 38,612, 248,484, 671,630 and 994,313.

The old nine points contribute exactly the zeros in their chirotope. In the contraction at each of these points, record the number of old directions incident to the new point. Every newly vanishing determinant involves exactly two old labels and is recorded at both. Accumulating these counts over the compatible pencil states therefore gives twice the number of new triples. The bound of three permits early pruning. Count suffixes fixed up to antipodal reversal by the signed actions of the deletion parent. Their Burnside mean counts inequivalent horizon markings. The rank-two deletion cases lie outside all four strata. A direct count of marking orbits in the nine-element FMM catalogue checked all four eight-line reference values independently.

Use the complete cache from the [abstract census replay](../abstract-census/README.md) and CountCore.cs from the [maximum-flat calculation](../maximum-flat/README.md). With Mono and Python 3 run the following in this directory. Standard Microsoft C# compiler output also works on Windows.

    mcs -optimize+ -out:Sparse.exe ../maximum-flat/CountCore.cs TripleCount.cs
    mono Sparse.exe 8 CACHE eight 3 sparse-eight.txt
    mono Sparse.exe 9 CACHE positive 3 sparse-positive.txt
    mono Sparse.exe 9 CACHE negative 3 sparse-negative.txt
    python sparse_control.py CACHE .

The reference gives the normalized per-parent SHA-256 values as well as the two subtotals by deletion-parent realizability. OpenAI Codex prepared and cross-checked this calculation.
