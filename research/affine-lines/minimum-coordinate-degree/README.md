# Minimum coordinate degree for ten planar points

Every realizable combinatorial type of ten distinct spanning points in the real projective plane has a realization over a real number field of degree at most three. Exactly **ten projective types require degree three**. The others admit rational or quadratic coordinates. The field can depend on the type.

| Minimum degree | Projective types | Distinguished-label orbits | Affine chamber orbits |
|---|---:|---:|---:|
| Exactly two | 188 | 1,784 | 6,038 |
| Exactly three | 10 | 94 | 311 |

Thus 311 affine point order types, identifying relabelings and reflections, require a cubic extension. The corresponding number for arrangements of nine affine lines is 94. Each of these types forces a cubic subfield in any field of realization. In particular these and only these real types have no straightedge-and-compass constructible realization from a rational starting frame. A constructible set of coordinates lies in a tower of quadratic extensions, whose degree is a power of two.

The [rational-density proof](../rational-density) reduces the irrational cases to incidence weight at least ten, and gives the totals 198, 1,878, and 6,349 before separating degree two from degree three. At weight ten every irrational type has a Perles deletion. The [Perles and higher-weight audit](../dense-minimum-fields) checks realizations in the golden-ratio field for all applicable extensions. At weight eleven the Perles cases have the same field of realization. The other 64 cases already have a proof excluding rational coordinates. This package supplies quadratic coordinates for the 17 for which the first published file used cubic samples. The other 47 retain their original quadratic witnesses. [Weight-ten classification](../weight-ten-fields) · [Weight-eleven classification](../weight-eleven-fields)

For the full sector of weight at least twelve, the independent projective-frame audit gives 32 types of minimum degree two and ten of minimum degree three. Its eliminants force an irreducible cubic in every admissible realization of each of the ten signed classes. In a field of realization a projective frame can be normalized over that same field. The forced frame parameter must therefore belong to it. Explicit cubic models give the matching degree upper bound. [Dense-sector eliminants and signed witnesses](../dense-minimum-fields)

| Discriminant of the forced cubic field | Projective types | Distinguished-label orbits | Affine chamber orbits |
|---:|---:|---:|---:|
| −23 | 8 | 74 | 244 |
| −44 | 1 | 10 | 34 |
| 49 | 1 | 10 | 33 |

Explicit polynomial substitutions between generators establish the field isomorphisms in this table. The different discriminants separate the three fields. The dense-sector audit checks these substitutions. A rational affine chart inside a prescribed chamber can be chosen over any of these real fields, since it is an open condition and rational directions are dense. Marking a specified projective label as the affine horizon uses a change of coordinates over the field of that realization.

## Reproduce the quadratic witnesses

From this directory run the following with Python, SymPy and Node.js.

    python replay.py --fields ../weight-eleven-fields --pencil ../ten-point-order-types/pencil.cjs

Each replacement lists an irreducible polynomial of degree two, an isolating interval selecting the positive square root, and the ten homogeneous coordinate vectors as polynomials in that root. The replay verifies all 7,680 bracket signs of the 64 models with exact polynomial remainder arithmetic and checks their full signed canonical keys. It invokes the earlier weight-eleven obstruction checks. The independent cubic audit and the earlier field classifications are required for the exclusion and completeness statements.

The 17 replacement models came from specializing the parameter in four of the published two-variable incidence charts to a rational number. In the other variable the incidence equation is quadratic. Taking both real roots and retaining each distinct determinant word gave a matching model for every target key. Explicit coordinates suffice for reproduction. OpenAI Codex with GPT-6.2 Astra researchers prepared the witness search and independent arithmetic checks.
