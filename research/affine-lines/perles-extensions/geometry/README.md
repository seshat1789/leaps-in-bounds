# Real extensions of the Perles parent on nine projective points

Of the 118 simple rank-three abstract ten-element projective types having a Perles deletion, exactly 111 are realizable over the reals. All 111 have explicit witnesses over the ordered field Q(√5), and none admits rational coordinates. They account for 1,042 marking orbits and 3,496 chamber orbits. The remaining seven account for 70 marking orbits and 230 chamber orbits. Their canonical keys agree exactly with the previously certified obstruction set restricted to this minor. These counts concern projective types admitting this particular deletion. Other irrational ten-point arrangements may exist.

## Exhaustiveness of the two models

Use the zero-based labels in the supplied nine-point chirotope. Send the unique four-point line 0123 to infinity, take 0 and 1 as the horizontal and vertical directions, and put 4 at the origin. Normalize 5=(1,0) and 6=(0,1). All coordinate changes through this point are defined over the realization field. The lines 157 and 068 force 7=(1,b) and 8=(a,1). The lines 247 and 348 fix the directions of 2 and 3 as (1,b) and (a,1). Parallelism along 367 and 258 gives a(b−1)=1 and b(a−1)=1. Consequently a=b and a²−a−1=0. Both real roots give valid homogeneous coordinates. Any ten-point realization restricts to one of these two normalized models after choosing labels. A rational realization would yield a rational root of the same quadratic. The original classification of this nine-point exception is due to [Fukuda, Miyata and Moriyama, Theorem 4.1](https://arxiv.org/abs/1204.0645).

The unique four-point line is a setwise invariant. Of its five exterior points, only 4 is on four triple lines. The replay considers every permutation of the four directions and of the four remaining finite points, discards permutations changing a zero bracket, and tries all 512 sign choices for the nine homogeneous coordinates. A global bracket sign is already available by negating all nine columns. Each root has exactly two alignments with the input signed word. Their four lists of 206 normalized extension suffixes have union size 206.

## Enumeration of each projective line arrangement

The 36 old pairs determine projective secants. Intersect every pair of distinct secants, identify proportionate coordinates exactly, and exclude the nine old vertices as possible new labels. This gives 33 eligible vertices. For each secant, its distinct vertices cut its projective circle into as many open intervals as vertices. For each pair of distinct vertices with fixed lifts u and v, the lifts u+v and u−v land on opposite connecting arcs. In particular for adjacent endpoints these candidates hit the intervening edge. Keep candidates contained in exactly one secant. The replay verifies the number of distinct edge sign vectors on each secant against its vertex count. There are 107 edges in total.

At each edge representative choose a parent point outside its supporting secant, then approach the edge from each side. Doubling a positive integer scale terminates once every previously nonzero bracket retains its sign and the former zeros have become nonzero. This gives an explicit point of each incident chamber. Every chamber has an edge. The exact sign count of 66 faces also equals 1+107−42 by the projective Euler formula. The word of 36 signs, up to simultaneous reversal, distinguishes these strata because sign cones are convex. Adding the 84 old signs specifies the entire extension.

## Replay

From this directory run the following commands with Python 3.11 or later. The second takes the directory containing the independent abstract census outputs extensions.tsv, types.jsonl and overlap.json.

    python enumerate.py
    python check.py ../abstract

The first command regenerates witnesses.jsonl in canonical suffix order. Each line contains the branch of √5, parent relabeling, column-sign mask, dimension label, and homogeneous coordinates for the new point. Each coordinate pair represents an integer plus an integer multiple of √5. The second command independently evaluates the six-term determinant, checks the old signs and new signs, checks all seven excluded keys against the earlier nonreal census, and prints the contents of reference.json. The reference contains all 118 projective keys partitioned by realizability. OpenAI Codex with GPT-6.2 Astra researchers prepared the enumeration and checks.
