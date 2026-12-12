"""Replay support incidence and the rational relaxation for every tail frame."""
import hashlib
import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path


def audit_source():
    source = Path(__file__).resolve().parents[2] / "source/einstein604-d11-N604.json"
    data = source.read_bytes()
    assert hashlib.sha256(data).hexdigest() == "25b0cd72351462ee3f74d10621212735d91d94161b8757c405b83e406786b6e6"
    rows = json.loads(data)["scaledPointsZSqrt2"]
    def gram(left, right):
        return (sum(a*c + 2*b*d for (a,b),(c,d) in zip(left,right)),
                sum(a*d + b*c for (a,b),(c,d) in zip(left,right)))
    def nonpositive(a, b):
        if a <= 0 and b <= 0:
            return True
        if a >= 0 and b >= 0:
            return False
        return a*a >= 2*b*b if a < 0 else a*a <= 2*b*b
    assert len(rows) == 604 and all(gram(r,r) == (36,0) for r in rows)
    for r,s in combinations(rows,2):
        a,b = gram(r,s)
        assert nonpositive(a-18,b)
    assert all(b == 0 and a % 3 == 0 for row in rows for a,b in row[:8])
    core = [tuple(a // 3 for a, _ in row) for row in rows if all(b == 0 for a, b in row)]
    assert len(set(core)) == len(core) == 496
    assert all(a % 3 == 0 for row in rows if all(b == 0 for a,b in row) for a,b in row)
    blocks = {}
    for row in core:
        support = frozenset(i for i, x in enumerate(row) if x)
        blocks.setdefault(support, set()).add(tuple(x for x in row if x))
    for support, signs in blocks.items():
        scale = 2 if len(support) == 1 else 1
        assert len(support) in (1, 4)
        assert signs == set(product((-scale, scale), repeat=len(support)))
    head = set(range(8))
    assert {next(iter(s)) for s in blocks if len(s) == 1} == head
    quads = [s for s in blocks if len(s) == 4 and s <= head]
    layers = [[s & head for s in blocks if j in s] for j in range(8, 11)]
    assert len(quads) == 6 and all(len(layer) == 8 for layer in layers)
    assert all(len(s) == 3 for layer in layers for s in layer)
    possible = []
    for k in range(5):
        for indices in combinations(head, k):
            support = set(indices)
            caps = [2 - max(len(s & support) for s in layer) for layer in layers]
            if max(len(s & support) for s in quads) <= 2 and min(caps) >= 0 and sum(x*x for x in caps) >= 4-k:
                possible.append(indices)
                assert not k or caps == [1,1,1]
    pairs = [set(p) for p in possible if len(p) == 2]
    assert len(possible) == 13 and len(pairs) == 4 and set.union(*pairs) == head
    all_blocks = quads + [s for layer in layers for s in layer]
    for indices in combinations(head, 2):
        pair = set(indices)
        covered = set().union(*(s for s in all_blocks if pair <= s))
        assert len(covered) >= 7
        for layer in layers:
            if pair in pairs:
                assert max(len(pair & s) for s in layer) == 1
            else:
                assert any(pair <= s for s in layer)
    for layer in layers:
        assert all(sum(i in s for s in layer) == 3 for i in head)
        assert all(any(s <= set(five) for s in layer) for five in combinations(head, 5))
    print("Signed core blocks, 13 eligible supports and all layer incidences verified.")


def solve(equations):
    """Return unique solution by elimination over rationals."""
    m = [list(map(Fraction, row)) for row in equations]
    for col in range(len(m)):
        pivot = next((i for i in range(col,len(m)) if m[i][col]), None)
        if pivot is None:
            return None
        m[pivot], m[col] = m[col], m[pivot]
        d = m[col][col]
        m[col] = [x/d for x in m[col]]
        for i in range(len(m)):
            if i != col and m[i][col]:
                factor = m[i][col]
                m[i] = [x-factor*y for x,y in zip(m[i],m[col])]
    return [row[-1] for row in m]


def audit_vertices():
    # Variables are consecutive differences of sorted head magnitudes, then w.
    coefficients = [
        (2,2,2,2,2,2,2,2,0), (0,0,0,0,0,0,0,0,100),
        (3,6,9,12,15,18,21,24,8), (1,2,2,3,3,3,3,3,0),
        (1,2,2,2,2,2,2,2,1), (0,0,1,2,3,3,3,3,1)]
    bounds = (1,41,8,1,1,1)
    best = Fraction(0)
    tested = 0
    for k in range(7):
        for active in combinations(range(6),k):
            for support in combinations(range(9),k):
                tested += 1
                v = solve([[coefficients[i][j] for j in support] + [bounds[i]] for i in active])
                if v is None or any(x <= 0 for x in v):
                    continue
                z = [Fraction(0)]*9
                for j,x in zip(support,v):
                    z[j] = x
                if any(sum(a*x for a,x in zip(row,z)) > b for row,b in zip(coefficients,bounds)):
                    continue
                best = max(best, sum(sum(z[i:8])**2 for i in range(8)) + 3*z[8]**2)
    assert tested == 5005 and best == Fraction(80197,90000)
    print(f"{tested} candidate bases; maximum squared norm of relaxation {best}.")


if __name__ == "__main__":
    audit_source()
    audit_vertices()
