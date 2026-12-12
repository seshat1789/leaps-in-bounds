# Checking the algebra behind three triangle packings

Run `python triangle-algebra-checks.py` from this folder, with Python 3.11
or newer and the standard library. The driver repeats all three calculations,
checks the [saved output](triangle-algebra-checks.json), and tests four
intentional errors in memory. Individual programs also run independently.

## Sixteen sites

[`radical_audit.py`](circle-in-equilateral-16/radical_audit.py) eliminates the
shared contacts of the two [labeled frames](circle-in-equilateral-16/PROOF.md)
without choosing square root branches. The eliminant has one positive
root. Reconstructing the coordinates as rational functions at that root
gives one lift in the prescribed charts. Exact sign queries check the
three radical choices, 240 pair distances and 96 wall inequalities.
The tests reverse one radical and move the free site too close to a corner.

## Eighteen sites

[`bridge.py`](circle-in-equilateral-18/bridge.py) links the
[scalar reconstruction](circle-in-equilateral-18/construction.py) to the
[31-variable contact system](circle-in-equilateral-18/contact_system.py).
The geometric identities give the contact equations at a scalar root.
After 31 more bisections the endpoints have opposite closure signs and
the entire coordinate enclosure lies in the contraction ball. Its unique
contact solution must therefore coincide with the scalar construction.
Side length is a coordinate, giving uniqueness in this refined interval.
The comparison leaves roots outside that interval uncounted. A deliberate
shift of the ball center makes the enclosures disjoint.

## Nineteen sites

[`degree.py`](circle-in-equilateral-19/degree.py) gives the primitive
integer minimal polynomial for the separation in a unit-side center
triangle. With coefficients in descending order the polynomial is

    11776 d^6 - 29232 d^5 + 27876 d^4 - 13500 d^3 + 3555 d^2 - 486 d + 27.

The root is strictly between 0.200321458983438 and 0.200321458983439.
The proof of degree uses an irreducible cubic and a field norm of −108.
Changing the substitution relating the cubic to separation fails the
coefficient check.

These are checks of the specific constructions. For exclusion of other
packings see the separate proofs for [16](circle-in-equilateral-16/PROOF.md),
[18](circle-in-equilateral-18/PROOF.md) and [19](circle-in-equilateral-19/PROOF.md).

Prepared and checked by OpenAI Codex with independent review.
