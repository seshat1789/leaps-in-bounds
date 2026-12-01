# Nine affine pseudolines by maximum projective concurrency

Adjoin the line at infinity and dualize to ten projective points. The rank-three marked counts by greatest number m of collinear points are as follows. The sole all-parallel arrangement has rank two and adds one further type.

| m | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Marked types | 3,113,660 | 785,839,279 | 158,078,927 | 3,245,770 | 36,206 | 356 | 11 | 2 |

Start from the [abstract census replay](../abstract-census/README.md). Deleting the marked point gives a unique parent. If its longest flat has size m, an extension has maximum m or m+1. The latter case occurs precisely when its new point belongs to at least one of the parent's longest flats. When m=2 the number of such markings is the total minus the uniform count. For m≥3, constrain the pencil rows of every member of a chosen flat to its direction. Inclusion–exclusion counts the union over all such flats. Only disjoint flats need simultaneous constraints because two intersecting old flats meet at a forbidden old point. For each signed parent action, count the fixed suffixes of this union up to reversal of the new column. Burnside averaging gives the marked count. Adding the missing near-pencil marking with a nonspanning deletion completes the rank-three distribution.

For an independent eight-line control, summarize.py computes the longest flat directly from the FMM nine-point chirotopes and counts the label orbits of their projective permutations. These counts match the extension calculation in each of the seven bins. For nine lines the sum in the five largest bins is 3,282,345. All five agree separately with the enumeration by deleting a member of a long flat and canonically deduplicating the resulting unmarked projective types.

## Reproduce the table

Use the complete cache from the abstract census as CACHE. Compile the two supplied source files together with Mono or Microsoft's standalone C# compiler. Mono users can run the following in this directory.

    mcs -optimize+ -out:Longest.exe CountCore.cs LongestMain.cs
    mono Longest.exe 8 CACHE eight eight.txt
    mono Longest.exe 9 CACHE positive positive.txt
    mono Longest.exe 9 CACHE negative negative.txt
    python summarize.py CACHE .

The three SHA-256 values in reference.json pin the complete per-parent streams after LF normalization. OpenAI Codex prepared this calculation as an independent check of the long-flat classification.
