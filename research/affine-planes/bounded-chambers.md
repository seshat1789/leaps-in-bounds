# Real plane arrangements with one or two bounded chambers

For arrangements of distinct, unlabeled planes in real three-space, the following are complete sequences for Open Problems 9, 10 and 11 of Stefan Forcey's *Counting Plane Arrangements via Oriented Matroids*. In the tetrahedron column it must be the **only bounded chamber**. Chambers are full-dimensional, and equivalence means an isomorphism of face posets. [Forcey, pp. 15–17](https://sforcey.github.io/sf34/planes_axioms.pdf)

| Number of planes | Tetrahedron as only bounded chamber | Exactly one bounded chamber | Exactly two bounded chambers |
|---:|---:|---:|---:|
| At most 3 | 0 | 0 | 0 |
| 4 | 1 | 1 | 0 |
| 5 | 2 | 4 | 7 |
| 6 | 2 | 5 | 24 |
| 7 | 0 | 0 | 20 |
| 8 or more | 0 | 0 | 0 |

Ava Knight constructed two six-plane types with the tetrahedral property and left completeness open. The count of two recovers that lower bound and supplies the upper bound. [Knight, *Arrangements of n Planes Resulting in One Bounded Tetrahedral Chamber*](https://ideaexchange.uakron.edu/honors_research_projects/2097/)

## Why the enumeration stops

An arrangement whose normals span fewer than three dimensions has a common direction of translation, so all its chambers are unbounded. For an essential arrangement of $n$ planes, adjoin the distinguished plane at infinity. Its $n+1$ homogeneous equations give a simple rank-four real vector matroid $M$. Conversely, taking any of its projective hyperplanes as the plane at infinity recovers an affine arrangement. The faces of this deconing have the equivalence described in the [census note](README.md).

Write $\chi_M(t)$ for the characteristic polynomial of $M$. The characteristic polynomial of its deconing is $\chi_M(t)/(t-1)$. Zaslavsky's theorem gives the number of bounded chambers as $(-1)^3\chi'_M(1)=\beta(M)$. Thus this number is independent of the plane chosen at infinity. Its chamber shapes can depend on that choice. [Zaslavsky, *Facing up to arrangements*](https://people.math.binghamton.edu/zaslav/Tpapers/index.html) · [Gioan and Las Vergnas on bounded regions](https://www.sciencedirect.com/science/article/pii/S0195669808002758)

The matroids of beta invariant one are the series-parallel networks in these ranks. The matroids of beta invariant two are the series-parallel extensions of the four-point line $U_{2,4}$ and the cycle matroid $M(K_4)$. A parallel extension leaves the simplification unchanged. A series extension increases rank by one and the number of points of the simplification by at most two. To see the latter, split a column $v$ into $(v,1)$ and $(0,1)$, with the other columns in the old coordinate hyperplane. If $v$ had parallel mates, their class still contributes $(v,0)$. Every other parallel class contributes exactly as before. [Oxley, Theorems 2.1 and 2.2](https://www.math.lsu.edu/~oxley/Crapos-beta-invariant.pdf#page=3)

At rank two the simple connected beta-one seed is $U_{2,3}$. Its three points can grow to at most seven at rank four. The beta-two seeds have four points at rank two and six points at rank three. Either can grow to at most eight points at rank four. One of these points represents infinity. The first two columns therefore vanish for $n\ge7$, and the third vanishes for $n\ge8$.

## Checking the finite cases

The [independent, standard-library Python program](few_chambers.py) generates the three seed arrangements and all the required rank-increasing extensions. There is one unlabeled oriented type for the real four-point line, since its points can be labeled in cyclic order. The graphic matroid $M(K_4)$ is regular and uniquely orientable up to reorientation. In either extension, expanding determinants along the added row gives the new oriented type from the old type and the split element. Retaining $(v,0)$ or omitting it covers both possibilities for a parallel mate. Conversely, both extensions are realizable, by adding a parallel copy before splitting when a mate is needed. This justifies enumerating at the level of simplified projective types. No projective classification file is required.

The program compares all maximal-minor signs modulo relabeling, changes of individual column signs and a global sign. Each orbit of possible marks under the surviving automorphisms gives one affine type. In rank four, intersecting every independent triple of projective hyperplanes gives every possible chamber ray, in both orientations. A sign pattern is a chamber if its compatible rays together are strict on every coordinate: their sum is then strictly feasible. With the marked coordinate positive, the chamber is bounded precisely when every one of its extreme rays is positive in that coordinate. A zero there gives a recession direction. The vertices of a bounded chamber correspond to its extreme rays, and a bounded three-dimensional chamber with four vertices is a tetrahedron.

```sh
python few_chambers.py
```

In the six-plane case the five possible sole bounded chambers have 4, 4, 5, 6 and 8 vertices. A second calculation using the full realizable catalog and a different signed-circuit and facet enumeration reproduced all the entries in the table.

## Positive numbers of bounded chambers

For Forcey's Problem 12, the numbers of types with at least one bounded chamber for $n=3,4,5,6,7$ are **0, 1, 15, 999, 1,404,397**. The five-plane count divides as four types with one bounded chamber, seven with two, three with three and one with four. These sum to 15. The problem statement prints 14. For seven planes, 935 essential types have zero bounded chambers, giving 1,405,332 − 935 = 1,404,397. The general formula for Problem 12 remains open in this work. [Forcey, §6](https://sforcey.github.io/sf34/planes_axioms.pdf)

The complementary count has a reduction to planar data. Let $A(n)$ count combinatorial types of $n$ distinct real affine lines in the plane, and let $P(n)$ count unmarked simple realizable projective types of rank three on $n$ elements. For $n\ge5$, the number of types of $n$ distinct planes with **zero** bounded chambers is

$$Z(n)=A(n)+P(n)+A(n-1)+n-6.$$

The first term counts the nonessential arrangements. An essential arrangement has zero bounded chambers exactly when its rank-four matroid on $n+1$ elements is disconnected. Its connected components have one of three rank partitions in this size range. Realizability and the oriented direct sum are determined componentwise. A marking selects an element orbit in a component, and isomorphic components can be exchanged.

- **Ranks 3 and 1.** There are $P(n)-1$ choices when marking the coloop, since the rank-three component must be connected and the only disconnected simple rank-three type of this size is a rank-two component plus a coloop. Marking inside the rank-three component gives $A(n-1)-3$ choices: among all affine types remove the rank-two all-parallel case and the two markings of the disconnected rank-three type.
- **Ranks 2 and 2.** Each connected simple rank-two component of size $k\ge3$ has one unlabeled oriented type and one marking orbit, by cyclic order on the projective line. The marked component and its counterpart can have any ordered sizes $k,\ell\ge3$ with $k+\ell=n+1$. There are $n-4$ choices, including the equal-size case only once.
- **Ranks 2, 1 and 1.** There are two marking choices: the rank-two component or one of the interchangeable coloops.

Summing recovers the formula. For $n=5,6,7$ it gives 59, 855 and 38,765 types, agreeing with the exhaustive censuses. For **eight planes** it gives **4,175,331** types with zero bounded chambers using $A(8)=4,132,609$, $P(8)=4,890$ and $A(7)=37,830$. All the simple rank-three types on eight elements are realizable. Subtracting $Z(n)$ from the total number of real plane types would give the positive-bounded count for larger $n$. [Eight-line computation](https://github.com/daniel-munro/leaps-in-bounds/pull/168) · [Finschi's projective catalog](https://finschi.com/math/om/?p=catom) · [Finschi and Fukuda, §§3.4–3.5](https://www.cs.mcgill.ca/~fukuda/download/paper/cgspc020924.pdf)

OpenAI Codex prepared these proofs and computations with GPT-6.2 Astra researchers. The classification of small beta invariants and the chamber-count theorem are the cited authors' results.
