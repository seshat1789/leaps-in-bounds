# Refining the local radius for the labeled t22a frame

Run `python -B refine.py` beside `radius.py`, `stress.py` and `frame.py`.
The reported closed radius applies to the maximum absolute Cartesian coordinate
displacement of the 20 frame sites, with fixed base midpoint and orientation.
The same-side triangle contains each smaller triangle in this normalization.

Suppose a nonzero feasible frame displacement has maximum coordinate magnitude
`D ≤ 1/n`. Put `v = d/D`, so at least one signed coordinate equals one.
For contact `ij`, expanding the squared separation gives
`−M_ij v ≤ ||v_i−v_j||²/(2n)`. For walls the right side is zero.

The program keeps upper bounds for both signs of each coordinate and both
signs of each coordinate difference along a contact. For each such target
`g`, a numerical LP proposes nonnegative weights. It changes variables when
proposing a difference target. All certificates are checked against the
original matrix and original coordinates. With integer weights `w` and
`G = 2^30`, rational intervals give an integer bound
`E ≥ ||Gg + Mᵀw||₁`. Since each coordinate of v has magnitude at most one,
if `c_ij` bounds `||v_i−v_j||²`, then

    G g·v ≤ E + Σ_pairs w_ij c_ij / (2n).

Initially each signed coordinate is bounded by one and each signed difference
by two. For each contact and each axis, intersect its two signed difference
bounds with those obtained by subtracting the endpoint coordinate intervals.
Use the larger signed endpoint for the absolute difference, square it, and
sum over both axes. Both extrema need not be simultaneously attainable, which
can only enlarge the bound. Applying the displayed inequality to every target
yields the next bounds. All divisions round upwards on the integer grid and
each update is intersected with the previous bound. Induction therefore
retains all feasible normalized displacements. If all 80 signed coordinate
bounds are strictly below one, the assumed displacement is impossible,
including at the reported radius itself.

The search compares reciprocal integer radii, using at most 100 simultaneous
updates per candidate. Failure to close at a larger radius gives no feasible
packing or obstruction to a stronger certificate. The claim concerns the
labeled frame. The two loose sites can still move.
