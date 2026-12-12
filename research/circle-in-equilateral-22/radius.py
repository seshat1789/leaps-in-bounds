"""Certify a local radius for the labeled t22a frame. Run python -B radius.py.

Write D for the largest absolute coordinate displacement. For every active
pair, nonoverlap gives -M_i d <= 4 D^2; for every wall, -M_i d <= 0.
For each signed coordinate vector g, seek y >= 0 with -M^T y close to g.
Then g.d <= 4 sum_pair(y) D^2 + ||g + M^T y||_1 D. Choose g attaining D.
Only the final rational inequalities constitute the certificate. No LP
optimality, invertibility or exact null stress is required.
"""
import json
from fractions import Fraction
from math import ceil

from stress import matrix


def propose(rows, bounds, coordinate, sign):
    """Floating primal simplex on free coordinates split into positive parts.

    Start from the slack basis at the origin. At optimum the objective row
    on the slack columns provides candidate nonnegative dual multipliers.
    """
    m, n = len(rows), len(rows[0])
    basis = list(range(2*n, 2*n+m))
    tab = [[-x for x in row] + row + [float(i == j) for j in range(m)] + [rhs]
           for i, (row, rhs) in enumerate(zip(rows, bounds))]
    obj = [0.] * len(tab[0])
    obj[coordinate], obj[n+coordinate] = -sign, sign
    tol = 1e-9
    for _ in range(5000):
        enter = next((j for j, x in enumerate(obj[:-1]) if x < -tol), None)
        if enter is None:
            return obj[2*n:-1]
        ratios = [(max(0., row[-1])/row[enter], i)
                  for i, row in enumerate(tab) if row[enter] > tol]
        if not ratios:
            raise ValueError("unbounded numerical proposal")
        best = min(r for r, _ in ratios)
        leave = min((i for r, i in ratios if r <= best + tol), key=basis.__getitem__)
        pivot = tab[leave][enter]
        new = [x/pivot for x in tab[leave]]
        for i, row in enumerate(tab + [obj]):
            if i != leave and abs(row[enter]) > 1e-14:
                factor = row[enter]
                row[:] = [x-factor*a for x, a in zip(row, new)]
                row[enter] = 0.
        tab[leave], basis[leave] = new, enter
    raise ValueError("numerical pivot limit")


def verify():
    exact = matrix()
    rows = list(exact.values())
    bounds = [int(key[0] != "wall") for key in exact]
    mid = [[float((a.lo+a.hi)/2) for a in row] for row in rows]
    scale = 2**38
    worst = Fraction(0)
    for j in range(len(mid[0])):
        for sign in (-1, 1):
            proposal = propose(mid, bounds, j, sign)
            y = [Fraction(max(0, round(x*scale)), scale) for x in proposal]
            lower = [Fraction(sign if k == j else 0) for k in range(len(mid[0]))]
            upper = lower.copy()
            for weight, row in zip(y, rows):
                if weight:
                    for k, a in enumerate(row):
                        lower[k] += weight*a.lo
                        upper[k] += weight*a.hi
            defect = sum(max(abs(l), abs(u)) for l, u in zip(lower, upper))
            if defect >= 1:
                raise ValueError(f"unusable signed certificate {j}, {sign}")
            pair_mass = sum(w*b for w, b in zip(y, bounds))
            constant = 4*pair_mass/(1-defect)
            if constant > worst:
                worst, active = constant, (j, sign)
    denominator = ceil(worst)
    return dict(radius_open=f"1/{denominator}", denominator=denominator,
                signed_bounds=2*len(mid[0]), limiting_coordinate_and_sign=active)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
