# Nineteen equal disks in an equilateral triangle

The [computer-assisted proof](PROOF.md) gives the minimum side for 19 unit disks and classifies equality up to triangle symmetries and relabeling. Its proposed value is approximately **13.448054458479138**. The proof specifies the exact algebraic number and reconstructs the pattern illustrated in [Graham and Lubachevsky, Figure 5.11](https://arxiv.org/pdf/math/0406252#page=37).

## Replay

Download this directory, preserving the binary XZ file, and run these commands from it with Python 3.10 or later and the standard library, including lzma.

```sh
python verify.py
python independent.py
python faults.py
```

All inputs are local. Each of the first two commands checks the full certificate. The third compares the reference maps and exercises 21 negative controls against both implementations, including a false supporting inequality, a missing child, and deletion of the sole tree using the local argument. Compare the outputs against [the recorded checks and file hashes](receipt.json). The large file can be read as a stream.

| Quantity | Expected |
| --- | ---: |
| Proof trees | 6,019 |
| Distinct masks after symmetries | 35,506 |
| Assignments covered | 74,613 |
| Individual trims | 1,638,469 |
| Splits | 158 |
| Pair contradictions | 5,799 |
| Linear contradictions | 377 |
| Local conclusions | 1 |
| Certified linear inequalities | 37,536 |
| Signed local objectives | 96 |

The leaf count equals the tree count plus the number of splits. Each global integer threshold and each weighted inequality is checked. Neither checker uses the original search code. The first uses [polynomial reduction](algebra.py), [a displacement proof](local_check.py) and [ordered-coordinate and halfspace tests](verify.py). The second uses [algebraic integer norms](local_audit.py), [vertex enumeration and difference hulls](independent.py). They share the problem reduction and the two data files. Run `python algebra.py` for the six coordinate maps, root intervals and all rounded contact vectors.

## Certificate format

Each line of the decompressed cover.json.xz is a JSON pair `[mask, stream]`. Bits of the mask identify required labels. The initial boxes, corner positions, scale, metric threshold and normalization by coordinate sum are given in [the argument](PROOF.md). The stream is a preorder traversal. Each ordinary word is a 32-bit unsigned integer with tag in bits 27–31. Bit zero is the least significant. A face from 0 to 2 indexes a lower coordinate bound, and 3 to 5 an upper bound.

| Tag | Payload | Meaning |
| --- | --- | --- |
| 0–24 | partner in bits 22–26, face in 19–21, threshold in 0–18 | Retain the specified bound for the tag's site. Exclude the opposite closed side using the partner. |
| 25 | labels in bits 5–9 and 0–4 | Incompatible pair, end branch. |
| 26 | label in bits 21–25, axis in 19–20, threshold in 0–18 | Split, first keeping the greater-or-equal side, then the less-or-equal side. |
| 27 | orientation index in low bits | All 19 sites are in the local boxes, end branch. |

The orientations are the six lexicographic permutations of three coordinates. Each box allows 339 units in each direction about the rounded reference coordinates.

A linear step in the stream is a JSON pair `[rows, objectives]`. Each row `[i,j,a,b,c]` represents $a(x_i-x_j)+b(y_i-y_j)\ge c$. An objective is `[target, weights]` with a list of zero-based row indices and nonnegative integer multipliers in pairs. The target $6i+k$ bounds face $k$ of label $i$, using negative coordinates for lower bounds and positive coordinates for upper bounds. The objective scale is $2^{36}$. A single target of $-1$ requires a strict contradiction with zero objective. The entire batch uses the same input boxes.

The second data file, weights.json, is an array of 96 rows. Order the 16 nonvertex sites by printed figure label, then the three axes, then signs minus and plus. Each row gives the integer weights of the 30 contact pairs in lexicographic order and the nine noncorner active walls in site and axis order. The local scale is $10^9$ with contact slack 220.

## How the proof was found

A search first classified occupancy masks up to symmetry. Repeated pair tests narrowed the coordinate intervals. On harder layouts, the search computed candidate straight-line bounds on feasible differences, solved small linear programs in two coordinates per movable point, then rounded multipliers and checked the integer bounds. It split a wide coordinate interval when this stalled. For the sole surviving neighborhood the same strategy on contact displacements supplied the local multipliers. The stored certificate bypasses the optimization and can be verified without a compiler or mathematical software.

OpenAI Codex prepared this contribution using separate search and verification tasks. This is a research release for scrutiny. No external peer review or Lean result is claimed.
