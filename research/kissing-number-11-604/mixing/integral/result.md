# Exact integral-head extension bound for the 496-center core

Fix the 496 rational Bianchi core centers, using vectors of length 2 and a compatibility threshold of 2 on inner products. Let every new vector have integral first eight coordinates and arbitrary real last three coordinates. Exactly **108 centers** can be added. In particular the 604-center packing already attains the largest size in this class.

## What integrality permits

The axial centers ±2eᵢ bound each head coordinate by one in absolute value. If S is its nonzero head support, a head-only block B bounds |B∩S| by two. Each tail axis j has eight signed blocks consisting of a head triple T and that tail coordinate. They bound |tⱼ| by minₜ(2−|T∩S|). The squared tail norm must be 4−|S|. Checking these inequalities for the 163 subsets of up to four head coordinates gives only the empty support, eight singletons, and four disjoint designated pairs. On every nonempty surviving support all three coordinate bounds are one. Thus singleton tails are cube corners. A two-head tail lies in the cube [−1,1]³ on the sphere of radius √2. The standard-library program `python verify.py` checks the signed blocks and all the subset tests directly on the original exact source file, as well as attainment by the full 604-row configuration.

## A bound for one two-head fiber

Fix both signed coordinates of a two-head fiber and call its k tails U. They have squared norm two and pairwise nonpositive dot products. Let C be the cube corners satisfying c·u≤1 for every u∈U. We prove

    2k + |C| ≤ 12.

First, k≤6. For completeness, consider the positive-semidefinite Gram matrix G of U, of rank at most three. Connect two indices when their dot product is negative. G splits into blocks on the connected components. Each singular block has nullity one. Indeed, the absolute value of a kernel vector still lies in the kernel: the coordinatewise absolute value cannot increase the Gram quadratic, whose minimum is zero. A zero coordinate of a nonnegative kernel vector propagates along all negative edges by the corresponding row equation. Hence any nonzero kernel vector has no zero coordinate in its connected block. Two independent kernel vectors would have a nontrivial linear combination with a zero coordinate. Every singular block has at least two indices. Therefore nullity is at most ⌊k/2⌋. When k=6 there are three singular two-element blocks, each an antipodal pair and orthogonal to the others. When k=5 there are at least two singular blocks and one has size two, giving at least one antipodal pair.

Each u fills at least two coordinates because its norm is √2 and its coordinates have absolute value at most one. Two different u cannot lie in the same closed orthant: their supports intersect, so their dot product in such an orthant would be positive. Each occupied orthant excludes its signed corner c since c·u=‖u‖₁≥√2>1. Hence |C|≤8−k, proving the bound for k≤4. For k=6 the three antipodal pairs form a scaled orthonormal basis. A compatible c would have squared projections on its three axes at most 1/2 each, contrary to ‖c‖²=3. Thus C is empty.

It remains to show |C|≤2 when k=5. If any tail has a zero coordinate, it occupies at least two closed orthants; disjointness of all occupied orthants excludes six or more corners. Otherwise choose the antipodal pair ±t. Flip coordinate signs so t is positive, and choose i minimizing tᵢ. The three remaining vectors lie in t⊥. None can have coordinate i of one sign and the other two of the opposite sign: orthogonality would give

    tᵢ|uᵢ| = tⱼ|uⱼ| + tₗ|uₗ| ≥ tᵢ (|uⱼ| + |uₗ|) > tᵢ.

The strict inequality follows because the latter two coordinates are nonzero and their squares sum to 2−uᵢ²≥1. This contradicts |uᵢ|≤1. Therefore the antipodal corner pair ±c with singleton-sign index i lies among the three unoccupied orthants. If |C|=3, both ±c must be compatible.

In that event |t·c|≤1. Write v for the projection of c on t⊥. Then ‖v‖²=3−(t·c)²/2≥5/2. For every one of the three remaining tails, use planar orthonormal coordinates (a,b) with first axis v/‖v‖. Compatibility with ±c gives |a|≤√(2/5), hence |b|≥√(8/5). Two of the three b's have the same sign, making their dot product at least 8/5−2/5>0. This contradiction proves the fiber bound.

## Counting and sharpness

For one designated pair, distribute its two-head vectors among the four signed fibers. Each singleton on either coordinate has a matching head sign in two fibers. It contributes a compatible cube corner to each of those two, since its head dot product with the fiber is one. Two contributing singletons cannot share a cube corner in a fiber. Equal signed head and corner would give the same point; singletons on different head axes with the same corner have dot product three. Summing the four inequalities gives at most 24 two-head vectors and singletons combined. The four designated pairs partition the head axes, so the total with nonzero head is at most 96. Pure tails form a three-dimensional kissing configuration, hence there are at most 12. The known construction has 96 two-head vectors and 12 pure tails. [Dimension-three kissing number and references](https://cohn.mit.edu/kissing-numbers/)

The local bound 24 can also be attained while using singletons. Fix one designated pair p,q. Take (±eₚ,c) for the four sign triples c of product +1. For each of the four signed two-head choices on p,q, take the four tails √(2/3)s where s has sign product −1. These give eight singletons and sixteen two-head vectors. Their pairwise dot products and compatibility with all 496 fixed rows are checked exactly in ℚ(√6) by `verify.py`. This construction proves local sharpness; the full 108-point extension is independently verified in ℚ(√2).
