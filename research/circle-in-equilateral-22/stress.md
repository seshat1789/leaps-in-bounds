# A certified neighborhood for the t22a frame

Normalize the minimum center separation to one, fix the base midpoint and orientation, and use the exact Cartesian frame of [derivation.md](derivation.md). If every Cartesian coordinate of the 20 labeled frame sites moves by **less than 1/136136**, a feasible packing in a center triangle of the same or smaller side must leave all 20 sites fixed. A strictly smaller triangle is then impossible since the original apex lies outside it. The two loose sites are unrestricted by this local certificate.

Run `python -B stress.py` beside `frame.py` with standard Python 3. The latter supplies rational intervals and the contact lists. The script constructs the radical coordinates directly. The recorded output gives 47 rows, a 40-row invertible minor with inverse infinity norm at most 14, minimum equilibrium weight at least 9999/1000000, and a total-to-minimum weight ratio at most 2431.

For each marked pair ij the row of M applied to a displacement d gives (p_i−p_j)·(d_i−d_j). Each marked wall row gives its inward unit normal dotted with the site's displacement. Exact unit contacts and wall ownership are supplied by the construction. Hold the six horizontal lattice stresses and the 9–20 stress at the rational values printed in the script. Let A be the 40 remaining rows. For its dyadic midpoint approximation A₀ each entry error is at most e. A floating-point inverse proposal is rounded to a dyadic matrix W; the proof uses only exact rational arithmetic after this step. With induced infinity norms the certified defect is

    δ = ‖I−WA₀‖∞ + 40e ‖W‖∞ < 1.

The Neumann series gives invertibility and ‖A⁻¹‖∞ ≤ ‖W‖∞/(1−δ) ≤ K = 14. For the proposed stresses λ₀, let r bound ‖Mᵀλ₀‖∞ using the rational midpoint and entrywise error e. Correct only the 40 free stresses by −A⁻ᵀ Mᵀλ₀. Each correction is bounded by 40Kr since the largest column sum of A⁻¹ is at most 40K. The certified minimum and sum bounds yield an exact positive equilibrium Mᵀλ=0 with Σλ/min λ ≤ Q = 2431.

Write D=‖d‖∞. Feasibility in a smaller concentric-base triangle implies feasibility in the original one by inclusion. Every active pair then satisfies (Md)ᵢ ≥ −‖d_i−d_j‖₂²/2 ≥ −4D²; a wall row satisfies (Md)ᵢ ≥ 0. Equilibrium therefore gives λᵢ(Md)ᵢ ≤ 4D² Σλ for every row, and ‖Md‖∞ ≤ 4QD². Inverting the minor gives D ≤ 4KQD². Every nonzero displacement thus has D ≥ 1/(4KQ) = 1/136136. The radius is a sufficient open bound; the proof makes no claim that it is sharp.
