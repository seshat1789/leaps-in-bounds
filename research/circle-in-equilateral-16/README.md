# Sixteen equal disks in an equilateral triangle

The two arrangements of Melissen and Schuur attain **exactly the same optimum**. The minimum side for 16 unit disks is approximately **12.713628774150546015**. Every optimal arrangement consists of one of two frames plus a movable disk. In matching orientations, the last center has the same three-arc region in both.

![Two frames and the location of the last center](frames.svg)

[Read the computer-assisted proof](PROOF.md) for the exact degree-ten specification of the center triangle, the construction, the global exclusion, the equality cases and the shape of the movement region.

## Replay

Download this directory, preserving the binary XZ file. With Python 3.10 or later and its standard library including lzma, run the following commands offline.

```sh
python verify.py
python independent.py
python faults.py
python cage.py
python cage_alt.py
python polynomial.py
python degree.py
```

The first two programs each check the construction, global cover and rigidity of both frames. The third compares the reference maps and exercises 27 negative controls against both implementations, including a false supporting inequality, a missing child, loss of the local cases and a duplicate orientation. The next two programs check the movement region using circle intersections and a dyadic cover, respectively. The last two derive the polynomial, isolate the root and certify irreducibility. Compare the outputs against [the recorded checks and file hashes](receipt.json).

| Quantity | Expected |
| --- | ---: |
| Proof trees | 1,720 |
| Distinct masks after symmetries | 10,084 |
| Assignments covered | 497,420 |
| Individual trims | 129,108 |
| Splits | 68 |
| Pair contradictions | 1,773 |
| Linear contradictions | 10 |
| Local conclusions | 5 |
| Certified linear inequalities | 4,072 |
| Signed local objectives per frame | 72 |

The leaf count equals the tree count plus the number of splits. Both checkers use integer and rational arithmetic. The first uses [the parameter r](construction.py), [a displacement proof](local_check.py) and [ordered-coordinate and halfspace tests](verify.py). The second uses [the parameter g](alternate.py), [vertex enumeration and difference hulls](independent.py). They share the problem reduction and the two data files. Run `python construction.py` for the rounded site maps, root intervals and all rounded contact vectors.

## Certificate format

Each line of the decompressed cover.json.xz is a JSON pair `[mask, stream]`. Bits of the mask identify required labels. The initial boxes, corner positions, scale, metric threshold and normalization by coordinate sum are given in [the argument](PROOF.md). The stream is a preorder traversal. Each ordinary word is a 32-bit unsigned integer with tag in bits 27–31. Bit zero is the least significant. A face from 0 to 2 indexes a lower coordinate bound, and 3 to 5 an upper bound.

| Tag | Payload | Meaning |
| --- | --- | --- |
| 0–24 | partner in bits 22–26, face in 19–21, threshold in 0–18 | Retain the specified bound for the tag's site. Exclude the opposite closed side using the partner. |
| 25 | labels in bits 5–9 and 0–4 | Incompatible pair, end branch. |
| 26 | label in bits 21–25, axis in 19–20, threshold in 0–18 | Split, first keeping the greater-or-equal side, then the less-or-equal side. |
| 27 | orientation index in low bits | The 15 indicated sites are in the local boxes, end branch. |

The orientations are the six lexicographic permutations of three coordinates for A, followed by those for B, starting with index zero. Each box allows 149 units in each direction about the rounded reference coordinates.

A linear step in the stream is a JSON pair `[rows, objectives]`. Each row `[i,j,a,b,c]` represents $a(x_i-x_j)+b(y_i-y_j)\ge c$. An objective is `[target, weights]` with a list of zero-based row indices and nonnegative integer multipliers in pairs. The target $6i+k$ bounds face $k$ of label $i$, using negative coordinates for lower bounds and positive coordinates for upper bounds. The objective scale is $2^{36}$. A single target of $-1$ requires a strict contradiction with zero objective. The entire batch uses the same input boxes.

The second data file, weights.json, contains two arrays of 72 rows, one for each frame in order A, B. Order the 12 nonvertex sites by site index, then the three axes, then signs minus and plus. Each row gives the integer weights of the 20 contact pairs in lexicographic order and the seven noncorner active walls in site and axis order. The contact vectors are rounded at scale $10^8$. The local objective scale is $10^{17}$ with contact slack 920000.

## Optional comparison and figure

To compare with Moki and Julio's enclosure, download [their pinned local_cert16.json](https://raw.githubusercontent.com/Hashirama1337s/moki-julio-circle-packing/748869dd623bc69ebe2d8f9ad34110147e391757/proofs/triangle16/out/local_cert16.json) and run `python compare.py local_cert16.json`. This checks the two coordinate lists, their incidences and separation intervals. The proof and all seven commands above are independent of this external file. To regenerate the illustration run `python plot.py`. Only the illustration uses approximate positions.

## How the proof was found

A search first classified occupancy masks up to symmetry. Repeated pair tests narrowed the coordinate intervals. On harder layouts, the search computed candidate straight-line bounds on feasible differences, solved small linear programs in two coordinates per movable point, then rounded multipliers and checked the integer bounds. It split a wide coordinate interval when this stalled. For the surviving neighborhoods the same strategy on contact displacements supplied local multipliers, excluding the movable site from these constraints. The stored certificate bypasses the optimization and can be verified without a compiler or mathematical software.

OpenAI Codex prepared this contribution using separate search and verification tasks. This is a research release for scrutiny. No external peer review or Lean result is claimed.
