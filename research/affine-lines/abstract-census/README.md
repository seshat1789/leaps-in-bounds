# Counting affine pseudoline arrangements

There are **950,314,212** combinatorial types of nine affine pseudolines, including parallelism and multiple intersections. Of these, **3,113,660** are in general position. The eight-pseudoline control gives 4,134,940 types, including 38,612 in general position. These counts use simple oriented matroids, so repeated pseudolines are excluded.

## Reproduce the census

Place replay.py, actions.cjs and extensions.cjs in one directory. Python 3.9 or later and Node.js 16 or later are sufficient. All calculations run on a single ordinary CPU core. The first command downloads the catalogues and writes intermediates to a local cache.

    python replay.py --cache ./cache

To use local downloads and avoid network access, supply all three inputs. Keep the eight-element Finschi catalogue as HTML.

    python replay.py --cache ./cache --eight ./om8.html --positive ./r_n9r3.zip --negative ./n_n9r6.zip

For the small control alone, run the following command.

    python replay.py --cache ./cache --control-only --eight ./om8.html

The program checks both ZIP hashes and the parsed sign catalogue for each input. A complete raw count stream is reusable only when its SHA-256 agrees with the reference. All signed automorphism groups and their corrections are recomputed. The output cache contains per-parent rows and census.json. The reference totals and SHA-256 digests of the row streams are in reference.json. No compiler, third-party packages, large unpublished input tables, or coordinates are required.

The nine-element parents are the 460,779 realizable and 274 nonrealizable simple projective types classified by Fukuda, Miyata and Moriyama. The nonrealizable archive is in dual rank six. The replay complements the basis and multiplies by its shuffle sign to recover colex rank-three chirotopes. The eight-element control uses Finschi's 4,890 simple rank-three types. [Classification paper](https://arxiv.org/abs/1204.0645) · [Realizable nine-element archive](https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip) · [Nonrealizable dual archive](https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip) · [Finschi eight-element catalogue](https://finschi.com/math/om/?p=catom&rank=3&card=8).

## What is counted

Distinguish a projective pseudoline as the line at infinity. Dually, delete the corresponding distinguished point x to obtain its parent P. With a fixed labeled chirotope of P, an extension supplies a suffix consisting of all signed triples (i,j,x). For an old point i, contracting i gives a rank-two chirotope. The direction of x may lie on an old ray or in an open sector. The routine enumerates these states from their cyclic order, respecting parallel classes. The loop state is omitted, which excludes coincidence of x and i. The choices at i and j must agree with antisymmetry of the common triple. At any old rich flat, the rank-two row also enforces consistent signs for its collinear old pairs. Thus the compatible suffixes give the cocircuit signatures of extensions: Las Vergnas's localization criterion tests the restrictions to each rank-two contraction. Fixing half of the states at one old pivot chooses one representative of each antipodal suffix pair. [Finschi, Theorem 5.2.4](https://finschi.com/math/publ/2001-08-31_Finschi_A-Graph-Theoretical-Approach-for-Reconstruction-and-Generation-of-Oriented-Matroids.pdf#page=142).

The group enumeration chooses one old pencil and tests possible images, both cyclic orders and all compatible permutations inside tied directions. Every accepted signed permutation preserves every original triple. In odd rank a reversal of the global chirotope sign may be absorbed by reversing all columns. The additional reorientation on the rank-two component of a near-pencil is included. Each action fixes an antipodal suffix when its image agrees at every pair up to one common sign. Burnside averaging gives the marked children of that parent. Distinct parents cannot have the same marked child because the parent is recovered by deletion.

| Parent catalogue | Antipodal suffixes | Uniform suffixes | Marked children | Uniform marked children |
|---|---:|---:|---:|---:|
| Eight elements | 4,329,162 | 47,490 | 4,134,938 | 38,612 |
| Nine elements, realizable parent | 954,119,998 | 3,186,569 | 949,972,187 | 3,113,450 |
| Nine elements, nonrealizable parent | 365,722 | 622 | 342,023 | 210 |

After summing the rank-three parents, add one central affine arrangement whose distinguished-point deletion has rank two, and one all-parallel arrangement whose projective rank is two. Both lie outside general position. The nine-element near-pencil is already in the parent catalogue. Its 40 antipodal suffixes give three marked extension types under the 32 signed lifts of its 16 parent permutations.

Forcey's Table 1 lists 4,134,939 for eight and leaves nine open under the convention excluding the all-parallel arrangement. The corresponding nine-line count here is **950,314,211**. Including the all-parallel arrangement adds one in each size. [Forcey, Table 1](https://arxiv.org/pdf/2504.11461#page=3).

A separate C# enumerator produced the same raw count and uniform count for each of the 460,779 positive, 274 negative and 4,890 control parents, including the SHA-256 commitments to the LF-terminated row streams. A separate signed-action calculation also matched every nontrivial symmetry correction.

The independent implementation constructs every pencil state from a ray and an infinitesimal transverse displacement. After the main replay, the following commands reproduce its positive rows on a system with Mono. The other catalogues use the same arguments with `9 negative-parents.txt` and 274 rows, or `8 eight-parents.txt` and 4,890 rows. The comparison receipt gives SHA-256 after normalizing line endings to LF.

    mcs -optimize+ -out:ExtensionCounts.exe ExtensionCounts.cs
    mono ExtensionCounts.exe 9 cache/positive-parents.txt cache/positive-native.txt 0 460779

OpenAI Codex with GPT-6.2 Astra researchers prepared and cross-checked these computations using the published catalogues.
