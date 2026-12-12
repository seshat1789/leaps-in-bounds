"""Check the minimal polynomial of the 19-point separation. Run python degree.py.

The published parametrization gives d = 3/(9+T), where B = 2b satisfies
B³−9B²+14B+8 = 0 and T = 3t is the positive square root of
Y = 9+18B−3B². The cubic is irreducible modulo 5 and hence over Q.
In K = Q(B), Y is nonrational by its coordinates in the basis 1,B,B².
The tower law therefore gives Q(Y) = K. Multiplication by Y in this
basis has determinant −108, its field norm. A square in K has a
nonnegative rational norm, so adjoining T doubles the degree. Since
T = 3/d−9, d also has degree six.

We compute the characteristic polynomial of Y, substitute (3/d−9)²,
clear the denominator, and divide out the content. The resulting sextic
annihilates d and has the degree just proved. The enclosure of the
positive t from algebra.root_bounds identifies its root. Monotonicity
of the cubic in Y on the reported interval rules out a second root.
This script verifies the algebraic description of the value; optimality
and attainment use the separate geometric certificate.
"""
import json
from fractions import Fraction
from math import ceil, comb, floor, gcd

from algebra import root_bounds


def check(condition, message):
    if not condition:
        raise ValueError(message)


def evaluate(coefficients, x):
    value = 0
    for coefficient in reversed(coefficients):
        value = value * x + coefficient
    return value


def verify():
    cubic = [8, 14, -9, 1]
    residues = [evaluate(cubic, i) % 5 for i in range(5)]
    check(0 not in residues, "cubic has a root modulo 5")

    # Columns are Y, B*Y and B²*Y, reducing B³ by the monic cubic.
    columns = [[9, 18, -3]]
    for _ in range(2):
        a, b, c = columns[-1]
        columns.append([-cubic[0]*c, a-cubic[1]*c, b-cubic[2]*c])
    (a, b, c), (d, e, f), (g, h, i) = zip(*columns)
    norm = a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)
    minors = (a*e-b*d) + (a*i-c*g) + (e*i-f*h)
    characteristic = [-norm, minors, -(a+e+i), 1]
    check(norm < 0 and characteristic == [108, -207, -30, 1],
          "unexpected multiplication matrix or norm")

    # d^6 * sum_j c_j * ((3−9d)/d)^(2j), in ascending powers.
    polynomial = [0]*7
    for j, coefficient in enumerate(characteristic):
        for k in range(2*j+1):
            polynomial[6-2*j+k] += (
                coefficient * comb(2*j, k) * 3**(2*j-k) * (-9)**k
            )
    content = gcd(*polynomial)
    polynomial = [x//content for x in polynomial]
    check(polynomial == [27, -486, 3555, -13500, 27876, -29232, 11776],
          "unexpected primitive separation polynomial")

    _, (t_lo, t_hi) = root_bounds()
    scale = 10**15
    lower = Fraction(floor(scale/(3+t_hi)), scale)
    upper = Fraction(ceil(scale/(3+t_lo)), scale)
    check(0 < lower < upper < Fraction(1, 3), "invalid separation interval")
    # Y=(3/d−9)² decreases here. Its least possible value suffices:
    # the cubic derivative is 3Y(Y−20)−207, increasing for Y>20.
    min_y = (3/upper-9)**2
    check(min_y > 20 and 3*min_y*(min_y-20) > 207, "monotonicity")
    check(evaluate(polynomial, lower) > 0 > evaluate(polynomial, upper),
          "failed strict separation-root bracket")
    return {
        "degree": 6,
        "minimal_polynomial_ascending": polynomial,
        "isolating_interval_open": [str(lower), str(upper)],
        "cubic_residues_mod_5": residues,
        "characteristic_polynomial_of_Y_ascending": characteristic,
        "norm_of_Y": norm,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
