# Seven affine planes in real three-space

Seven distinct affine planes in real three-space have **1,443,162 combinatorial types** under relabeling of planes and reversal of their side signs. Exactly **1,443,154** types admit equations with integer coefficients. The calculation uses the published classification of realizable oriented matroids, including degeneracies.

The [bounded-chamber note](bounded-chambers.md) gives complete sequences for Forcey's Open Problems 9–11. Its two-second Python enumeration works without the large archived dataset.

| Class | Number of types |
|---|---:|
| Essential real arrangements | 1,405,332 |
| Nonessential real arrangements | 37,830 |
| All real arrangements | 1,443,162 |
| In general position | 19,934 |

## What is counted

The covectors of an arrangement record, for every point, the side of each plane containing that point or a zero for incidence. This also describes the face-poset convention. From the poset one can recover the adjacency graph of the chambers. Distances in this graph count separating planes, since a generic segment between chambers crosses each separating plane once. Each edge thus divides the chambers into the two sets closer to its opposite endpoints. These cuts recover the planes and their side signs up to relabeling and reversal. The chambers incident with a lower-dimensional face determine its covector: a coordinate is zero precisely when both sides occur among those chambers. Conversely, boundary incidence is the usual specialization order on covectors. Reflections are included in this equivalence.

Adjoining a distinguished plane at infinity to an essential arrangement gives a simple realizable projective type of rank four on eight elements. The projective type is specified by the signs of its 70 maximal minors, up to relabeling, reorientation of individual elements, and a common sign. A projective transformation can send any chosen plane to infinity. Consequently each projective type contributes the number of orbits of its eight elements under these signed symmetries. [Finschi and Fukuda, §§2–3](https://www.cs.mcgill.ca/~fukuda/download/paper/cgspc020924.pdf)

In the nonessential case the normals span at most a plane. Quotienting out a common direction yields an arrangement of seven distinct affine lines in the plane when the normal rank is two. Taking its product with a line reverses this construction. Normal rank one adds the single all-parallel type, already included in the seven-line total of 37,830. Integer witnesses exist for all of them. [Seven-line catalog and generator](https://leapsinbounds.org/constants/affine-line-arrangements-7/)

## Counting the realizable markings

Fukuda, Miyata and Moriyama classify 177,504 realizable projective classes of rank four on eight elements. Their archived file of realizable acyclic order types has 10,559,305 records. Every real projective class has an acyclic reorientation, obtained by orienting the representative vectors into one open halfspace. The index supplied here picks one row of this published file for each projective class. The replay verifies that all selected rows have inequivalent signed chirotopes. Their number equals the authors' independently published total, so the list is exhaustive. [Classification, Theorems 1.1 and 1.2](https://arxiv.org/abs/1204.0645) · [Archived original order types](https://web.archive.org/web/20110722080533id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/order_type84.zip)

| Marking orbits per projective class | Projective classes |
|---:|---:|
| 1 | 20 |
| 2 | 110 |
| 3 | 61 |
| 4 | 1,772 |
| 5 | 975 |
| 6 | 1,449 |
| 7 | 684 |
| 8 | 172,433 |

The weighted sum is 1,405,332. Among these, the 2,604 uniform projective classes give 19,934 markings in general position.

Forcey's Table 1 gives 1,472,049 abstract types and identifies this value with the number of arrangements of seven straight planes. Of its essential abstract markings, 28,887 come from nonrealizable projective types. Subtracting them gives the real total above. The distinction arises because seven affine planes have **eight** elements after projectivization, with the plane at infinity distinguished. [Forcey, Table 1](https://sforcey.github.io/sf34/planes_axioms.pdf) · [Finschi and Fukuda, Table 3](https://www.cs.mcgill.ca/~fukuda/download/paper/cgspc020924.pdf)

## Rational realizations

Fukuda, Miyata and Moriyama identify exactly two realizable projective classes here that require irrational coordinates. One can identify both by the nine dependent four-element subsets of the golden-ratio matroid in Baker, Lorscheid and Zhang. Its representation requires a solution of $x^2+x=1$. The replay tests the dependent subsets under all 40,320 relabelings. Exactly two classes match, each with four marking orbits. A rational plane can be sent to infinity by a rational transformation. Conversely, rational affine equations yield a rational projective realization after adjoining infinity. Clearing denominators gives the integer-equation count of 1,443,162 − 8 = **1,443,154**. [Fukuda, Miyata and Moriyama, Theorem 4.1](https://arxiv.org/abs/1204.0645) · [Baker, Lorscheid and Zhang, Appendix A.3.5](https://escholarship.org/content/qt78w5q7gt/qt78w5q7gt.pdf#page=63)

## Replay

Use Python 3.11 or newer and Node.js 18 or newer. Download the original `order_type84.zip` from the authors' archive linked above, then run these commands from this directory.

```sh
python extract.py order_type84.zip representatives.txt
node count.cjs representatives.txt
```

The extractor checks the ZIP's SHA-256, streams its single text member and selects the listed one-based row numbers. The counter verifies distinctness and computes the orbit histogram, uniform subset and irrational exceptions. It uses standard libraries and integer arithmetic.

For a fixed labeling, elementary binary elimination gives a canonical representative modulo all element signs and the global sign. To reduce the set of labelings, the checker uses products of complementary minors multiplied by the parity of their concatenation. Relabeling and reorientation can change all these products by one common sign. The program therefore considers both signs when refining the colors of the eight labels. Within ties it attempts every order, compares complete normalized chirotopes, and collects the label permutations connecting equivalent minimal orders. These permutations give precisely the marking orbits.

Independent implementations separately reduced the full acyclic catalog, checked membership of every representative against the original archive, and counted the signed marking symmetries of every representative. This replay relies on the classification authors' realizability decisions. OpenAI Codex prepared the affine calculation with GPT-6.2 Astra researchers.

## Counting finite vertices

Forcey's Problem 13 asks how many types of $n$ planes have exactly $n$ zero-dimensional faces. For $n=3,4,5,6,7$ the counts are **0, 1, 4, 17, 40**. To verify the seven-plane coefficient, the counter lists every rank-three flat of the eight-element projective configuration by closing independent triples. After choosing a mark $e$ for infinity, the finite vertices are exactly the flats that omit $e$. Among the projective configurations, 31 have a marking that gives exactly seven vertices. Their qualifying marking orbits contribute 40 affine types. The nonessential arrangements all have a common translation direction and have no zero-dimensional faces. [Forcey, Problem 13](https://sforcey.github.io/sf34/planes_axioms.pdf)

The sequence is unbounded. For any partition $n=k+h$ with $2\le k\le h$, take $k$ planes $y=t_i x$ and $h$ planes $z=s_j(x+1)$ for distinct rational slopes within each family. The first planes share the vertical axis and the second share the skew line $x=-1,z=0$. Every finite vertex is one of the $h$ points $(0,0,s_j)$ or the $k$ points $(-1,-t_i,0)$. Every triple of planes from both families meets at one of these points. Their respective multiplicities are $k+1$ and $h+1$. The largest vertex multiplicity distinguishes the different partitions. This gives at least $\lfloor n/2\rfloor-1$ types for every $n\ge4$. A formula for the number of types for arbitrary $n$ remains open here.
