# Eighteen equal disks in an equilateral triangle

The [computer-assisted proof](PROOF.md) gives the minimum side for 18 unit disks and classifies equality up to triangle symmetries and relabeling. Its proposed value is approximately **13.293790434223423646**. The proof specifies the exact algebraic number and reconstructs the pattern illustrated in [Graham and Lubachevsky, Figure 2.2](https://arxiv.org/pdf/math/0406252#page=7).

## Replay

Download this directory, preserving the binary XZ file, and run these commands from it with Python 3.10 or later and the standard library, including lzma.

```sh
python verify.py
python independent.py
python faults.py
```

All inputs are local. Each of the first two commands checks the full certificate. The third compares the reference maps and exercises 23 negative controls against both implementations, including a false supporting inequality, a missing child, and deletion of the sole tree using the local argument. Compare the outputs against [the recorded checks and file hashes](receipt.json). The large file can be read as a stream.

| Quantity | Expected |
| --- | ---: |
| Proof trees | 7,387 |
| Distinct masks after symmetries | 43,785 |
| Assignments covered | 170,544 |
| Individual trims | 932,817 |
| Splits | 209 |
| Pair contradictions | 7,513 |
| Linear contradictions | 82 |
| Local conclusions | 1 |
| Certified linear inequalities | 16,140 |
| Signed local objectives | 90 |

The leaf count equals the tree count plus the number of splits. Each global integer threshold and each weighted inequality is checked. Neither checker uses the original search code. The first uses [a scalar closure equation](construction.py), [a displacement proof](local_check.py) and [ordered-coordinate and halfspace tests](verify.py). The second uses [a 31-variable rational contraction proof](contact_system.py), [vertex enumeration and difference hulls](independent.py). They share the problem reduction and the two data files. Run `python construction.py` for the six coordinate maps, root intervals and all rounded contact vectors.

## Certificate format

Each line of the decompressed cover.json.xz is a JSON pair `[mask, stream]`. Bits of the mask identify required labels. The initial boxes, corner positions, scale, metric threshold and normalization by coordinate sum are given in [the argument](PROOF.md). The stream is a preorder traversal. Each ordinary word is a 42-bit unsigned integer with tag in bits 37–41. Bit zero is the least significant. A face from 0 to 2 indexes a lower coordinate bound, and 3 to 5 an upper bound.

| Tag | Payload | Meaning |
| --- | --- | --- |
| 0–24 | partner in bits 32–36, face in 29–31, threshold in 0–28 | Retain the specified bound for the tag's site. Exclude the opposite closed side using the partner. |
| 25 | labels in bits 5–9 and 0–4 | Incompatible pair, end branch. |
| 26 | label in bits 31–35, axis in 29–30, threshold in 0–28 | Split, first keeping the greater-or-equal side, then the less-or-equal side. |
| 27 | orientation index in low bits | All 18 sites are in the local boxes, end branch. |

The orientations are the six lexicographic permutations of three coordinates. The movable sites allow 1999 units in each direction about the rounded reference coordinates, except sites 2, 12 and 15, which allow 29999. The three vertex sites are exact.

A linear step in the stream is a JSON pair `[rows, objectives]`. Each row `[i,j,a,b,c]` represents $a(x_i-x_j)+b(y_i-y_j)\ge c$. An objective is `[target, weights]` with a list of zero-based row indices and nonnegative integer multipliers in pairs. The target $6i+k$ bounds face $k$ of label $i$, using negative coordinates for lower bounds and positive coordinates for upper bounds. The objective scale is $2^{64}$. A single target of $-1$ requires a strict contradiction with zero objective. The entire batch uses the same input boxes.

The second data file, weights.json, is an array of 90 rows. Order the 15 nonvertex sites by printed figure label, then the three axes, then signs minus and plus. Each row gives the integer weights of the 26 contact pairs in lexicographic order and the eight noncorner active walls in site and axis order. The local scale is $10^{17}$. The allowed contact slack depends on the two site radii as described in the proof.

## How the proof was found

A search first classified occupancy masks up to symmetry. Repeated pair tests narrowed the coordinate intervals. On harder layouts, the search computed candidate straight-line bounds on feasible differences, solved small linear programs in two coordinates per movable point, then rounded multipliers and checked the integer bounds. It split a wide coordinate interval when this stalled. For the sole surviving neighborhood the same strategy on contact displacements supplied the local multipliers. The stored certificate bypasses the optimization and can be verified without a compiler or mathematical software.

OpenAI Codex prepared this contribution using separate search and verification tasks. This is a research release for scrutiny. No external peer review or Lean result is claimed.
