"""Verify the exact infinitesimal bar rank of the fixed 1,106-point core.

Run with ordinary Python 3, without -O. No third-party dependencies.
"""
from functools import reduce
from hashlib import sha256
from math import gcd
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
WITNESS = "e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41"


def ternary_row(entries):
    """Two disjoint bit masks store the entries equal to one and two in F3."""
    ones = twos = 0
    for column, value in enumerate(entries):
        if value % 3 == 1:
            ones |= 1 << column
        elif value % 3 == 2:
            twos |= 1 << column
    return ones, twos


def insert(basis, row):
    ones, twos = row
    while ones | twos:
        occupied = ones | twos
        first = occupied & -occupied
        pivot = first.bit_length() - 1
        if pivot not in basis:
            basis[pivot] = (ones, twos) if ones & first else (twos, ones)
            return True
        other_ones, other_twos = basis[pivot]
        if ones & first:
            other_ones, other_twos = other_twos, other_ones
        other = other_ones | other_twos
        # 0+1 and 2+2 give 1. Likewise 0+2 and 1+1 give 2.
        ones, twos = (
            (ones & ~other) | (other_ones & ~occupied) | (twos & other_twos),
            (twos & ~other) | (other_twos & ~occupied) | (ones & other_ones),
        )
    return False


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all certificate checks are active.")
    raw = (HERE / "1154.txt").read_bytes()
    assert sha256(raw).hexdigest() == WITNESS
    points = [tuple(map(int, line.split())) for line in raw.splitlines() if line.strip()]
    points = [p for p in points if max(map(abs, p)) != 38]
    assert len(points) == 1106 and all(sum(x*x for x in p) == 1936 for p in points)
    normals = [ternary_row(x // reduce(gcd, p) for x in p) for p in points]
    contacts = [set() for _ in points]
    for i, p in enumerate(points):
        for j in range(i):
            if sum(x*y for x, y in zip(p, points[j])) == 968:
                contacts[i].add(j)
                contacts[j].add(i)
    assert sum(map(len, contacts)) == 2*59568

    seed = json.loads((HERE / "rigid-seed.json").read_text())
    assert len(seed) == len(set(seed)) == 326 and seed == sorted(seed)
    assert all(0 <= i < len(points) for i in seed)
    seed_span = {}
    for i in seed:
        insert(seed_span, normals[i])
    assert len(seed_span) == 13

    offsets = {i: 13*k for k, i in enumerate(seed)}
    basis = {}
    for i in seed:
        a, b = normals[i]
        insert(basis, (a << offsets[i], b << offsets[i]))
        for j in sorted(contacts[i].intersection(offsets)):
            if j >= i:
                continue
            c, d = normals[j]
            insert(basis, ((a << offsets[j]) | (c << offsets[i]),
                           (b << offsets[j]) | (d << offsets[i])))
    assert len(basis) == 4160 == 13*len(seed) - 78

    def pinned(i, fixed):
        local = {}
        insert(local, normals[i])
        for j in sorted(contacts[i] & fixed):
            if insert(local, normals[j]) and len(local) == 13:
                return True
        return False

    fixed = set(seed)
    layers = []
    while len(fixed) < len(points):
        additional = [i for i in range(len(points)) if i not in fixed and pinned(i, fixed)]
        assert additional
        fixed.update(additional)
        layers.append(len(additional))
    assert layers == [768, 12]
    print(json.dumps({"seed_rank_mod_3": len(basis), "seed_points": len(seed),
                      "propagation_layers": layers, "core_points": len(fixed),
                      "real_bar_rank": 13*len(fixed)-78, "rotation_dimension": 78}))


if __name__ == "__main__":
    main()
