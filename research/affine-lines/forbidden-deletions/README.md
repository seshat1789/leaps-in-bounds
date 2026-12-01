# Nine-line exclusions from nonrealizable deletions

Exactly **307,280 nonuniform** and **183 uniform** simple rank-three projective types on ten elements have at least one nonrealizable nine-element deletion. They account for **3,071,408 nonuniform marked types** and **1,802 uniform marked types**. Each such ten-element type is nonrealizable because deleting a point from a real vector configuration preserves realizability. This census leaves open types whose every nine-element restriction is realizable.

## Replay

Use Python 3.10 or later and Node.js 18 or later. The program uses only the standard libraries. Obtain the Fukuda–Miyata–Moriyama archive named `n_n9r6.zip`, then run this command from the directory containing the scripts. A renamed archive also works.

```sh
python replay.py /path/to/n_n9r6.zip
```

The expected archive SHA-256 is `a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7`. The program verifies this digest, computes the census, checks every field in `expected.json`, and prints the result as JSON. It reads no other catalog or network resource and writes no intermediate files. The archive is distributed by its authors. [FMM classification, Theorem 4.1](https://arxiv.org/abs/1204.0645) · [Archived source ZIP](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip)

## Why the enumeration is exhaustive

1. **Start from the forbidden deletions.** FMM classify all nine-element realizable and nonrealizable types. Dualize the 274 nonrealizable rank-six representatives to rank three. For each increasing triple, its dual sign is the sign of the complementary ordered six-tuple multiplied by the parity of the permutation taking the triple followed by that complement to the standard order. Both source and output use colexicographic basis order, comparing the largest differing label first.
2. **Choose a direction in each pencil.** Fix an old pivot *p*. The brackets χ(p,i,j) give a rank-two contraction and hence a cyclic sequence of oriented rays, with possible ties. A simple extension by *x* places its direction either on one old ray or in a neighboring open sector. The row of signs χ(p,j,x) for each possibility is obtained from a signed ray *a*, or from that ray perturbed to one side using a nonparallel ray *b*. In signs, use ±χ(p,j,a) if it is nonzero and the signed bracket with *b* otherwise. Rank-two pencils are realizable even when the parent is not.
3. **Match and verify the rows.** Search the nine pencil domains under χ(i,j,x) = −χ(j,i,x). Keep the smaller of each suffix and its global sign reversal, corresponding to the two signs of the new column. Each candidate is checked against the three-term Grassmann–Plücker relations in **all ten** single-element contractions. For old pivots the program reuses a completed check if exactly the same contraction row recurs within the same parent. The support check on every four-set allows 0, 1 or 4 collinear triples, so the declared lines form a simple rank-three matroid. Nonzero rows exclude parallel or loop extensions. Rank-three matroid support together with the three-term relations gives the chirotope axioms. The resulting 365,722 signed suffixes, of which 365,100 are nonuniform completions, exhaust simple extensions of the input parents up to the sign of *x*. [Finschi and Fukuda, definitions and enumeration](https://www.cs.mcgill.ca/~fukuda/download/paper/cgspc020924.pdf)
4. **Identify projective classes.** Point labels and column reorientations are free. Mark a point of least-frequent incidence color, retaining all ties for that color. A mark induces a cyclic order of groups in its rank-two pencil. Enumerate all minimum invariant cuts, both traversal directions and all equal-color permutations inside tied groups. For each resulting label order, choose the first four-point projective frame. Its four triple-sign equations have a unique column reorientation making all four minors positive. The binary 4-by-4 matrix with zeros on the diagonal and ones off it is its own inverse. Normalize each other column using its first nonzero bracket with two frame columns. A global chirotope reversal is absorbed by flipping all columns in odd rank. The minimum normalized ternary chirotope is a lossless class key. Every equivalence carries the candidate label orders onto one another. Conversely, equal keys give an explicit relabeling and reorientation.
5. **Count distinct markings.** Choose any label order attaining the minimum key. Every other attaining order gives an automorphism by matching positions in the two orders. Conversely, every automorphism maps the reference order to another attaining order. Their induced label orbits therefore count the inequivalent ways to mark the class, even when two deletions yield isomorphic parents.

## Independent checks

Two separately written extension searches agreed on every suffix of every parent. Two distinct projective canonicalizers then agreed on the complete equivalence relation across the 365,100 nonuniform rows. One used projective frames with a four-minor normalization; the other used its own frame search and binary sign-equation reduction. The verification compared the arrays of class identifiers entry by entry in both directions. The replay checks their common SHA-256.

To reproduce the fingerprints, visit parents in archive order. Sort the 36-character suffixes in ASCII order after minimizing each against its reversal of all signs. Hash their LF-terminated stream. For the partition fingerprint omit uniform completions and replace every remaining row by the zero-based index of the first row in its class, encoded as four little-endian bytes. The two hashes and expected counts are in `expected.json`.

A clean replay using Python 3.13.13 and Node.js 24.22.1 took 91 seconds. A separate direct comparison of all marked keys reproduced both marking totals. The matching partitions and the histogram of label-orbit counts are recorded in `verification.json`.

A separate classification of the ten labelled deletions of each nonuniform class found 272,684 classes with exactly one nonrealizable deletion and 34,596 with two. Among the latter, 5,094 have two isomorphic nonrealizable deletions. This diagnostic is independent of the upper-bound calculation.

## Consequence for real affine nine-line arrangements

Adjoin a marked line at infinity and dualize. A rank-three projective type has at most ten choices of mark. Finschi counts 95,052,532 simple rank-three projective types on ten elements, of which 312,356 are uniform. Remove the 307,280 forbidden nonuniform classes before allotting ten markings per remaining class. The realizable near-pencil has only two marking orbits, reducing its allowance by eight. Add the exact 3,111,341 realizable uniform marked types and the one all-parallel rank-two type. This gives

```text
1 + 10 × (95,052,532 − 312,356 − 307,280) − 8 + 3,111,341 = 947,440,294.
```

The 183 forbidden uniform classes are reported separately because the uniform summand already counts real arrangements. [Finschi’s catalog](https://finschi.com/math/om/?p=catom&rank=3&card=10) · [Christ’s affine catalog](https://geometry.inf.ethz.ch/christt/linearr/)

OpenAI Codex with GPT-6.2 Astra researchers wrote the replay and computed these extension and marking counts. The nine-element realizability classification and sign archive are due to Komei Fukuda, Hiroyuki Miyata and Sonoko Moriyama.


