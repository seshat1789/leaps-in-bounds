"""Verify the geometric inputs to stress.matrix() exactly. Run python -B link.py.

The boundary frame uses abscissa xi with the base midpoint at 2; the stress
frame puts the midpoint at 0. Translation changes neither pair differences
nor displacement coordinates. Columns 2*j, 2*j+1 correspond to x,y of the
j-th frame label in increasing order. The exact rows below are positive on
motions increasing clearance. The conventions are M*d >= 0 for an active
wall and M*d >= -||d_i-d_j||²/2 for an active pair. Consequently a
nonnegative weight can multiply -M*d in the upper-bound calculation; a
signed coordinate objective +e_j or -e_j has residual g + M^T*weight.
This script verifies the geometric matrix. It does not generate LP weights.
"""

import json
from fractions import Fraction
from itertools import combinations

import boundary
import stress


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    a, _, _, _, _, _, shifted, _, _ = boundary.frame()
    labels = sorted(shifted)
    require(labels == [i for i in range(1, 23) if i not in (3, 5)], "wrong frame labels")
    points = {i: (x-2, y) for i, (x, y) in shifted.items()}
    zero = boundary.Z
    c = 2+a
    left, right, apex = (-c, zero), (c, zero), (zero, boundary.R3*c)
    require(points[22] == left and points[12] == right and points[17] == apex,
            "base midpoint, scale, or orientation mismatch")
    columns = {label: 2*j for j, label in enumerate(labels)}
    width = 2 * len(labels)

    def row(coeffs):
        result = [zero]*width
        for label, (x, y) in coeffs.items():
            j = columns[label]
            result[j:j+2] = [x, y]
        return result

    rows = {}
    for i, j in combinations(labels, 2):
        dx, dy = boundary.minus(points[i], points[j])
        sq = dx*dx + dy*dy
        require(sq >= 1, f"overlap at {i,j}")
        if sq == 1:
            # Half the gradient of ||p_i-p_j||², in its two labeled blocks.
            rows[i, j] = row({i: (dx, dy), j: (-dx, -dy)})
    pairs = len(rows)
    require(pairs == 31, f"found {pairs} active pair rows")

    # Base, left, right in stress.matrix order. Traverse each edge with the
    # interior on the left. Rotate its tangent by +90° to get the normal.
    for k, (start, end, opposite) in enumerate(((left, right, apex),
                                                 (apex, left, right),
                                                 (right, apex, left))):
        dx, dy = boundary.minus(end, start)
        side = 2*c
        require(side > 0 and dx*dx+dy*dy == side*side, "incorrect wall length")
        normal = (-dy/side, dx/side)
        require(boundary.dot(normal, normal) == 1, "wall normalization")
        require(boundary.dot(boundary.minus(opposite, start), normal) > 0, "wall points outward")
        for i in labels:
            clearance = boundary.dot(boundary.minus(points[i], start), normal)
            require(clearance >= 0, f"label {i} outside wall {k}")
            if clearance == 0:
                rows["wall", k, i] = row({i: normal})

    intervals = stress.matrix()
    require(len(rows) == 47, f"found {len(rows)-pairs} active walls")
    require(list(intervals) == list(rows), "matrix row keys or order differ from exact incidences")
    for label, coeffs in rows.items():
        bounds = intervals[label]
        require(len(bounds) == width, f"wrong column count for {label}")
        for j, (value, box) in enumerate(zip(coeffs, bounds)):
            require(isinstance(box.lo, Fraction) and isinstance(box.hi, Fraction),
                    f"non-rational interval in {label}, column {j}")
            # K's comparisons use outward rational approximations refined
            # until strict ordering is decided, and exact basis equality.
            require(box.lo <= value <= box.hi,
                    f"coefficient outside enclosure: row {label}, label {labels[j//2]}, axis {'xy'[j%2]}")
    return {"pairs": pairs, "walls": len(rows)-pairs, "columns": width,
            "enclosures_checked": len(rows)*width, "frame_labels_in_xy_order": labels}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
