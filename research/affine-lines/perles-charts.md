# Five affine charts of the Perles configuration

Fukuda, Miyata and Moriyama identify the Perles configuration as the unique realizable projective type on nine points of rank three that has no rational realization. The following calculation uses the zero-based labels of record 456390 in their matrix archive. It explains both the rational obstruction and why this one projective type accounts for five affine types of eight lines. [Fukuda, Miyata and Moriyama, Theorem 4.1](https://arxiv.org/abs/1204.0645) · [Pak and Wilson, Lemma 3.1 and Figure 1](https://www.math.ucla.edu/~pak/papers/Fary-full31.pdf)

## The rational obstruction

The points 0, 1, 2 and 3 lie on one line. Send that line to infinity. Use the directions 0 and 1 for the horizontal and vertical axes, respectively. Set point 4 at the origin and use 5 and 6 to fix the two coordinate units. These changes of coordinates are defined over the field of the original realization.

| Point | Affine position |
|---|---|
| 4 | $(0,0)$ |
| 5 | $(1,0)$ |
| 6 | $(0,1)$ |
| 7 | $(1,b)$ |
| 8 | $(a,1)$ |

The incidences $(1,5,7)$ and $(0,6,8)$ give the last two entries. From $(2,4,7)$ and $(3,4,8)$ the directions at infinity of 2 and 3 are $(1,b)$ and $(a,1)$. Now $(3,6,7)$ makes $(1,b-1)$ parallel to $(a,1)$, while $(2,5,8)$ makes $(a-1,1)$ parallel to $(1,b)$. Thus

$$a(b-1)=1,\qquad b(a-1)=1.$$

Subtracting gives $a=b$. Their common value satisfies $t^2-t-1=0$, so a rational realization is impossible. Taking $t=(1+\sqrt5)/2$ supplies an explicit real realization. Direct calculation of all 84 triple determinants gives the catalog's signed type up to relabeling and choice of homogeneous column signs.

## The five choices of a marked point

In the dual description of an eight-line affine arrangement, a choice of one projective point represents the line at infinity. Its orbit under the symmetries of the projective type determines the affine type.

The line containing four points is unique. Among the five other points, only 4 is on four triple lines, so every symmetry fixes 4. For each of the four directions $i$, let $x_i$ be the finite point joined to 4 in that direction. These four points are 5, 6, 7 and 8, respectively. In direction $i$ there is exactly one further pair of finite points joined by a line in that direction. Among the four $x_j$, exactly one occurs in neither of the two pairs. Sending $i$ to this missing index gives the cycle $(0\;2\;1\;3)$. Every incidence symmetry commutes with the cycle and therefore acts on the four directions by one of its powers.

The directions in cyclic order on the horizon are $0,3,2,1$, with slopes $0,1/t,t,\infty$. The cycle sends the opposite pair $\{0,2\}$ to the adjacent pair $\{2,1\}$. Hence neither the cycle nor its inverse preserves this order up to reversal. The square is realized by exchanging the two affine coordinates. Thus the five orbits are

$$\{0,1\},\quad\{2,3\},\quad\{4\},\quad\{5,6\},\quad\{7,8\}.$$

Choosing one representative per orbit and sending its dual line to infinity gives five pairwise inequivalent eight-line arrangements over $\mathbb Q(\sqrt5)$. A rational realization of any one would yield a rational realization of Perles' projective configuration by adjoining its horizon.

OpenAI Codex with GPT-6.2 Astra researchers prepared this coordinate calculation. The irrationality theorem and the projective classification are due to the cited authors.
