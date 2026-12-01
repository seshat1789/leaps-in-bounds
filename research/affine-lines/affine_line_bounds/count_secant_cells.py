from array import array
from itertools import combinations
from math import gcd, lcm
from pathlib import Path
import re
import sys
import perles
from zipfile import ZipFile


RATIONAL = re.compile(rb"v\d\d=(-?\d+)/([1-9]\d*)")
PAIRS = list(combinations(range(9), 2))
TRIPLES = [(i,j,k) for k in range(2,9) for j in range(1,k) for i in range(j)]


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0])


def primitive(vector):
    x, y, z = vector
    divisor = gcd(x, y, z)
    if (x or y or z) < 0:
        divisor = -divisor
    return (x // divisor, y // divisor, z // divisor)


def integer_columns(rows):
    coords = [RATIONAL.findall(row) for row in rows]
    if any(len(row) != 9 for row in coords):
        raise ValueError("Expected 27 rational entries")
    points = []
    for column in zip(*coords):
        fractions = [(int(a), int(b)) for a,b in column]
        k = lcm(*(b for _,b in fractions))
        points.append(tuple(a*(k//b) for a,b in fractions))
    return points


def normalized_cross(a, b):
    return primitive(cross(a, b))


def placement_counts(points, intersect):
    support = {}
    for i, j in PAIRS:
        line = intersect(points[i], points[j])
        support[line] = support.get(line, 0) | (1 << i) | (1 << j)
    rich = [labels for labels in support.values() if labels.bit_count() >= 3]
    if any(labels.bit_count() == 8 for labels in rich):
        return 0, 0, 0  # Near-pencil handled separately.
    fixed_points = sum(1 << i for i in range(9)
                       if sum(bool(labels & (1 << i)) for labels in rich) >= 2)
    indexed = list(support.items())
    fixed_lines = sum(1 << i for i, (_, labels) in enumerate(indexed)
                      if labels.bit_count() >= 3 or labels & fixed_points == labels)
    old_incidence = sum(labels.bit_count() for _, labels in indexed)
    crossings = {}
    for (i, (a, left)), (j, (b, right)) in combinations(enumerate(indexed), 2):
        if left & right:
            continue
        point = intersect(a, b)
        crossings[point] = crossings.get(point, 0) | (1 << i) | (1 << j)

    edges, vertices, bonus = old_incidence, 0, 0
    for lines in crossings.values():
        degree = lines.bit_count()
        rigid = (lines & fixed_lines).bit_count()
        pairs = degree * (degree - 1) // 2
        edges += 2 * pairs
        vertices += pairs
        if rigid >= 3:
            edges -= rigid * (rigid - 2)
            vertices -= rigid * (rigid - 1) // 2 - 1
        if degree >= 3 and rigid < degree:
            bonus += 1
    generic = 2 * edges - 8
    return generic, generic + bonus, vertices


def checked_counts(header, rows, signs):
    if any(b"sqrt" in row for row in rows):
        if header.strip() != b"NO:456390" or signs != perles.SIGNS:
            raise ValueError("Unexpected irrational matrix")
        points = list(zip(*perles.ROWS))
        values = [perles.determinant_sign(points[i], points[j], points[k])
                  for i, j, k in TRIPLES]
        # The FMM irrational matrix uses the opposite overall chirotope sign.
        values = [-value for value in values]
        intersect = perles.normalized_cross
    else:
        points = integer_columns(rows)
        normals = {(i, j): cross(points[i], points[j]) for i, j in PAIRS}
        values = [sum(x*y for x, y in zip(normals[i, j], points[k]))
                  for i, j, k in TRIPLES]
        intersect = normalized_cross
    computed = bytes(43 if value > 0 else 45 if value < 0 else 48 for value in values)
    if computed != signs:
        raise ValueError(f"Chirotope mismatch in {header.strip()!r}")
    return placement_counts(points, intersect)


def build_scores(matrices, positive, outputs):
    indices = {signs: i for i, signs in enumerate(positive.read_bytes().splitlines())}
    if len(indices) != 460779:
        raise ValueError("Unexpected positive catalogue length")
    arrays = [array("H", [0]) * len(indices) for _ in outputs]
    seen = set()
    with ZipFile(matrices) as archive:
        for member in sorted(archive.namelist()):
            with archive.open(member) as data:
                for header in data:
                    if not header.strip():
                        continue
                    signs = next(data).strip()
                    index = indices[signs]
                    if index in seen or not header.startswith(b"NO:"):
                        raise ValueError("Unexpected matrix record")
                    seen.add(index)
                    scores = checked_counts(header, [next(data) for _ in range(3)], signs)
                    for result, score in zip(arrays, scores, strict=True):
                        result[index] = score
            print(f"Checked {len(seen):,} matrices", flush=True)
    if len(seen) != len(indices):
        raise ValueError("Incomplete matrix archive")
    for result, path in zip(arrays, outputs, strict=True):
        if sys.byteorder != "little":
            result.byteswap()
        path.write_bytes(result.tobytes())

