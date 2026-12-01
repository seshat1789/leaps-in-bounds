"""Audit real and rational eight-line counts from published projective catalogs.

Usage: python count_affine_eight.py n_n9r6.zip [r_n9r3.zip]
Uses only the Python standard library. The second archive verifies the Perles
identification and the integer-realizable count.
"""
import argparse
from collections import Counter
import hashlib
from itertools import combinations, permutations, product
from operator import itemgetter
from pathlib import Path
from zipfile import ZipFile

N = 9
ABSTRACT_ESSENTIAL = 4_134_939
ARCHIVES = {
    "n_n9r6.txt": "a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7",
    "r_n9r3.txt": "297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139",
}


def read_catalog(path, member, count):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVES[member]:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    with ZipFile(path) as archive:
        rows = archive.read(member).decode("ascii").splitlines()
    assert len(rows) == len(set(rows)) == count
    assert all(len(s) == 84 and set(s) <= set("0+-") for s in rows)
    return rows


def action_data(rank):
    bases = sorted(combinations(range(N), rank), key=lambda b: b[::-1])
    index = {b: i for i, b in enumerate(bases)}
    action = {}
    for p in permutations(range(N), rank):
        inversions = sum(a > b for a, b in combinations(p, 2)) % 2
        action[p] = index[tuple(sorted(p))], inversions
    getters = [itemgetter(*b) for b in bases]
    equations = [(1 << N) | sum(1 << e for e in b) for b in bases]
    return bases, action, getters, equations


def support_permutations(bases, zeros):
    # The number of zero bases containing each element is invariant.
    weights = [sum(e in bases[i] for i in zeros) for e in range(N)]
    groups = [tuple(i for i, w in enumerate(weights) if w == k)
              for k in sorted(set(weights))]
    for images in product(*(permutations(g) for g in groups)):
        p = list(range(N))
        for group, image in zip(groups, images):
            for i, j in zip(group, image):
                p[i] = j
        yield p


def label_orbits(s, data):
    bases, action, getters, equations = data
    zeros = {i for i, sign in enumerate(s) if sign == "0"}
    signs = [int(sign == "-") for sign in s]
    # Prepare a fixed row-elimination sequence. Each dependent row gives the
    # indices of independent right-hand-side bits whose XOR must equal its RHS.
    pivots = {}
    checks = []
    independent_count = 0
    for i, row in enumerate(equations):
        if i in zeros:
            continue
        combination = 0
        while row:
            pivot = row.bit_length() - 1
            if pivot not in pivots:
                break
            other, previous = pivots[pivot]
            row ^= other
            combination ^= previous
        if row:
            bit = 1 << independent_count
            pivots[row.bit_length() - 1] = (row, combination ^ bit)
            checks.append((i, bit, 0))
            independent_count += 1
        else:
            checks.append((i, 0, combination))
    orbits = [set() for _ in range(N)]
    for p in support_permutations(bases, zeros):
        if any(action[getters[i](p)][0] not in zeros for i in zeros):
            continue
        selected = 0
        for i, bit, combination in checks:
            image, parity = action[getters[i](p)]
            rhs = parity ^ signs[image] ^ signs[i]
            if bit:
                selected |= rhs * bit
            elif (selected & combination).bit_count() % 2 != rhs:
                break
        else:
            for i, j in enumerate(p):
                orbits[i].add(j)
    unique = sorted({tuple(sorted(o)) for o in orbits})
    assert sorted(e for o in unique for e in o) == list(range(N))
    return unique


def find_perles(rows, data):
    # Pak and Wilson, Theorem 1.1 proof, p.6: one four-point line and eight triples.
    lines = [(1, 2, 3, 4), (2, 5, 8), (1, 5, 9), (4, 7, 8), (3, 7, 9),
             (2, 6, 9), (4, 5, 6), (1, 6, 7), (3, 6, 8)]
    bases, action, getters, _ = data
    zero = {bases.index(tuple(v - 1 for v in b))
            for line in lines for b in combinations(line, 3)}
    target = {}
    for i, s in enumerate(rows):
        if s.count("0") == len(zero):
            pattern = frozenset(j for j, sign in enumerate(s) if sign == "0")
            target.setdefault(pattern, []).append(i)
    hits = set()
    for p in permutations(range(N)):
        z = frozenset(action[getters[j](p)][0] for j in zero)
        hits.update(target.get(z, ()))
    assert len(hits) == 1
    i = hits.pop()
    return i + 1, label_orbits(rows[i], data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nonrealizable_duals", type=Path)
    parser.add_argument("realizable", type=Path, nargs="?")
    args = parser.parse_args()
    small = read_catalog(args.nonrealizable_duals, "n_n9r6.txt", 274)
    six = action_data(6)
    histogram = Counter(len(label_orbits(s, six)) for s in small)
    excluded = sum(k * n for k, n in histogram.items())
    real = ABSTRACT_ESSENTIAL + 1 - excluded
    print("Nonrealizable classes by number of label orbits:", sorted(histogram.items()))
    print("Excluded markings:", excluded)
    print("Real affine types:", real)
    if args.realizable:
        rows = read_catalog(args.realizable, "r_n9r3.txt", 460_779)
        row, orbits = find_perles(rows, action_data(3))
        print("Perles catalog row (one-based):", row)
        print("Perles label orbits (zero-based):", orbits)
        print("Integer-realizable affine types:", real - len(orbits))


if __name__ == "__main__":
    main()
