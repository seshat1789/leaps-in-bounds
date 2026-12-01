"""Catalogue-free enumeration of arrangements with one or two bounded chambers.

Run: python few_chambers.py
Requires only the standard library. Points below are columns of a homogeneous
hyperplane matrix; the marked column specifies the affine chart.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product


def determinant(columns):
    if len(columns) == 1:
        return columns[0][0]
    return sum((-1)**j * v[0] * determinant([w[1:] for i, w in enumerate(columns) if i != j])
               for j, v in enumerate(columns))


def parity(order):
    return (-1)**sum(a > b for a, b in combinations(order, 2))


@lru_cache(maxsize=None)
def basis_table(n, rank):
    bases = list(combinations(range(n), rank))
    ordered = {}
    for k, basis in enumerate(bases):
        for perm in permutations(basis):
            ordered[perm] = k, parity(perm)
    # Each nonzero minor imposes one equation on the element signs and global sign.
    equations = [(1 << n) | sum(1 << i for i in b) for b in bases]
    return bases, ordered, equations


def chirotope(matrix):
    bases, _, _ = basis_table(len(matrix), len(matrix[0]))
    values = [determinant([matrix[j] for j in b]) for b in bases]
    return tuple((v > 0) - (v < 0) for v in values)


def canonical(matrix):
    n, rank = len(matrix), len(matrix[0])
    bases, ordered, equations = basis_table(n, rank)
    signs = chirotope(matrix)
    # Relabelings preserve the numbers of vanishing minors incident with each
    # vertex and pair. Equal-color labels are still tried in every possible order.
    zeros = [b for b, s in zip(bases, signs) if not s]
    groups = {}
    for i in range(n):
        key = (sum(i in b for b in zeros),
               tuple(sorted(sum(i in b and j in b for b in zeros) for j in range(n) if i != j)))
        groups.setdefault(key, []).append(i)
    buckets = [list(permutations(groups[k])) for k in sorted(groups)]
    best = None
    for parts in product(*buckets):
        order = tuple(v for group in parts for v in group)
        pivots = {}
        encoded = bytearray()
        for b, equation in zip(bases, equations):
            k, permutation_sign = ordered[tuple(order[i] for i in b)]
            value = signs[k] * permutation_sign
            if value == 0:
                encoded.append(0)
                continue
            rhs = int(value < 0)
            while equation:
                leading = equation.bit_length()
                if leading not in pivots:
                    pivots[leading] = equation, rhs
                    rhs = 0
                    break
                old_row, old_rhs = pivots[leading]
                equation ^= old_row
                rhs ^= old_rhs
            encoded.append(1 + rhs)
        key = bytes(encoded)
        if best is None or key < best:
            best, orders = key, [order]
        elif key == best:
            orders.append(order)
    # All labelings achieving this same normalized form differ by automorphisms.
    # Each column of these orders gives exactly one orbit of possible marks.
    marking_orbits = sorted(set(tuple(sorted({o[i] for o in orders})) for i in range(n)))
    assert sorted(i for orbit in marking_orbits for i in orbit) == list(range(n))
    return (n, rank, best), marking_orbits


def extensions(matrix, i):
    # Splitting v in series creates (v,1) and (0,1). If v had parallel mates
    # before the split, one representative (v,0) remains after simplification.
    v = matrix[i]
    common = [w + (0,) for j, w in enumerate(matrix) if j != i]
    split = common + [v + (1,), (0,) * len(v) + (1,)]
    return split, split + [v + (0,)]


def bounded_vertices(matrix, mark):
    n = len(matrix)
    assert len(matrix[0]) == 4
    rays = set()
    # A ray of a rank-four chamber is cut out by three independent hyperplanes.
    # Its signs are the determinants against the remaining columns.
    for triple in combinations(range(n), 3):
        cols = [matrix[i] for i in triple]
        values = [determinant(cols + [v]) for v in matrix]
        p = sum(1 << i for i, x in enumerate(values) if x > 0)
        m = sum(1 << i for i, x in enumerate(values) if x < 0)
        if p or m:
            rays.update(((p, m), (m, p)))
    vertices = []
    full = (1 << n) - 1
    for chamber in range(1 << n):
        if not (chamber & (1 << mark)):
            continue
        extremes = [(p, m) for p, m in rays if not (m & chamber or p & (full ^ chamber))]
        covered = 0
        for p, m in extremes:
            covered |= p | m
        if covered != full:
            continue  # No strictly feasible point: this sign vector is not a chamber.
        if all(p & (1 << mark) for p, _ in extremes):
            vertices.append(len(extremes))
    return sorted(vertices)


def cycle_matroid_k4():
    # Reduced incidence matrix for K4, with one vertex row omitted.
    return [tuple(int(i == a) - int(i == b) for i in range(3))
            for a, b in combinations(range(4), 2)]


def count(seed_matrices, beta):
    todo = list(seed_matrices)
    seen = set()
    by_n = Counter()
    tetrahedra = Counter()
    shapes = Counter()
    while todo:
        matrix = todo.pop()
        key, orbits = canonical(matrix)
        if key in seen:
            continue
        seen.add(key)
        n = len(matrix) - 1
        if len(matrix[0]) < 4:
            for orbit in orbits:
                todo.extend(extensions(matrix, orbit[0]))
            continue
        for orbit in orbits:
            vertices = bounded_vertices(matrix, orbit[0])
            assert len(vertices) == beta, (n, matrix, orbit, vertices)
            by_n[n] += 1
            if vertices == [4]:
                tetrahedra[n] += 1
            if beta == 1:
                shapes[n, vertices[0]] += 1
    print("bounded chambers", beta, "number of affine types", sorted(by_n.items()))
    if beta == 1:
        print("unique bounded tetrahedron", sorted(tetrahedra.items()))
        print("(planes, bounded vertices) and frequency", sorted(shapes.items()))
    return by_n, tetrahedra


if __name__ == "__main__":
    triangle = [(1, 0), (0, 1), (1, 1)]
    one, tetra = count([triangle], 1)
    two, _ = count([triangle + [(1, 2)], cycle_matroid_k4()], 2)
    assert one == {4: 1, 5: 4, 6: 5}
    assert tetra == {4: 1, 5: 2, 6: 2}
    assert two == {5: 7, 6: 24, 7: 20}
