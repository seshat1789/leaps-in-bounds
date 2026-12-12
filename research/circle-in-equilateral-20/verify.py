"""Replay the normalized twenty-center obstruction. Run with python verify.py.

The only input is certificate.json.gz next to this file. Integer arithmetic verifies every
geometric rule on a product of two simplices and every leaf on a product of
twenty simplices. The last stage checks all five-absent-cell patterns, modulo
permutation of the three coordinates.
"""
import gzip
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, gcd
from pathlib import Path


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


AXES = range(3)
LABEL = [tuple((a, b, level-a-b)) for level in (4, 3)
         for a in range(level+1) for b in range(level+1-a)]
CELLS = range(len(LABEL))
UP = [sum(label) == 4 for label in LABEL]
STATS = Counter()


def expression(term):
    """Return a constant and a sparse list of (cell, mass-index, coefficient)."""
    kind, i, j, *axes = term
    t = axes[0]
    if kind == "turn":
        return 1, [(i, t, -1), (j, axes[1], -1)]
    weights = [(t, 1)] if kind == "axis" else [(t, 4), (axes[1], 1)]
    constant = -weights[0][1]
    entries = []
    for axis, scale in weights:
        constant += scale * (LABEL[i][axis] - LABEL[j][axis]
                             + int(not UP[i]) - int(not UP[j]))
        entries.extend([(i, axis, scale if UP[i] else -scale),
                        (j, axis, -scale if UP[j] else scale)])
    return constant, entries


def parse(term):
    require(isinstance(term, list) and term, "missing term")
    require(type(term[0]) is str and term[0] in ("axis", "cut", "turn"), term)
    require(len(term) == (4 if term[0] == "axis" else 5), term)
    require(all(type(x) is int for x in term[1:]), term)
    require(term[1] in CELLS and term[2] in CELLS and term[1] != term[2], term)
    require(all(t in AXES for t in term[3:]), term)
    return tuple(term)


def reduced(constant, entries, i, j):
    """Eliminate the last barycentric weight of each cell. Return affine row."""
    row = [constant, 0, 0, 0, 0]
    for cell, t, scale in entries:
        require(cell in (i, j), "constraint involves a third center")
        offset = 1 if cell == i else 3
        if t < 2:
            row[offset+t] += scale
        else:
            row[0] += scale
            row[offset] -= scale
            row[offset+1] -= scale
    return tuple(row)


def vertex(rows):
    """Unique intersection of four affine hyperplanes, in homogeneous integers."""
    matrix = [list(row[1:]) + [-row[0]] for row in rows]
    for col in range(4):
        pivot = next((k for k in range(col, 4) if matrix[k][col]), None)
        if pivot is None:
            return None
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        lead = matrix[col]
        for k, row in enumerate(matrix):
            if k != col and row[col]:
                a, b = lead[col], row[col]
                result = [a*x-b*y for x, y in zip(row, lead)]
                divisor = gcd(*result) or 1
                matrix[k] = [x//divisor for x in result]
    # A common positive denominator keeps comparisons exact without fractions.
    den = 1
    for i, row in enumerate(matrix):
        den *= abs(row[i])
    return (den,) + tuple((den//row[i])*row[-1] for i, row in enumerate(matrix))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


@lru_cache(maxsize=None)
def certify_geometry(denied, deltas):
    """If all candidate strict comparisons fail, verify squared distance ≤ 2."""
    simplex = [(0,-1,0,0,0), (0,0,-1,0,0), (-1,1,1,0,0),
               (0,0,0,-1,0), (0,0,0,0,-1), (-1,0,0,1,1)]
    constraints = tuple(simplex) + denied
    # The polytope is bounded. Every nonempty polytope has vertices, including
    # lower-dimensional ones. Each has four independent tight constraints.
    # A convex quadratic attains its maximum at one of these vertices.
    for active in combinations(constraints, 4):
        v = vertex(active)
        if v is None or any(dot(row, v) > 0 for row in constraints):
            continue
        require(sum(dot(row, v)**2 for row in deltas) <= 2*v[0]**2,
                ("invalid geometric implication", denied, deltas, v))
    STATS["geometry_polytopes"] += 1


def verify_disjunction(i, j, alternatives):
    denied = tuple(sorted(reduced(*expression(term), i, j) for term in alternatives))
    deltas = []
    for t in AXES:
        c, entries = expression(("axis", i, j, t))
        deltas.append(reduced(c+1, entries, i, j))
    certify_geometry(denied, tuple(deltas))


def rules():
    ordinary = set()
    lower, upper = [], []
    # An upper pair of masses from a single simplex sums to at most one.
    for i in CELLS:
        for a,b in combinations(AXES, 2):
            upper.append(((i,a),(i,b)))
    for i in CELLS:
        for j in CELLS:
            if i == j:
                continue
            delta = [x-y for x,y in zip(LABEL[i],LABEL[j])]
            for t in AXES:
                if UP[i] and not UP[j] and delta == [int(a == t) for a in AXES]:
                    term = ("axis",i,j,t)
                    ordinary.add(term)
                    lower.append(((i,t),(j,t)))
            for a,b in permutations(AXES,2):
                if UP[i] == UP[j] and delta == [int(t == a)-int(t == b) for t in AXES]:
                    u,v = (b,a) if UP[i] else (a,b)
                    ordinary.add(("turn",i,j,u,v))
                c = 3-a-b
                if UP[i] and not UP[j] and delta == [(-1 if t == c else 1) for t in AXES]:
                    ordinary.add(("turn",i,j,c,c))
    for term in sorted(ordinary):
        verify_disjunction(term[1],term[2],[term])
        if term[0] == "turn":
            _,i,j,a,b = term
            upper.append(((i,a),(j,b)))
    return ordinary, lower, upper


def check_tree(node, active, allowed):
    if isinstance(node, dict):
        require(set(node) == {"split","cases"}, "unrecognized split fields")
        split = [parse(x) for x in node["split"]]
        require(split and len(split) == len(set(split)) == len(node["cases"]), "bad branches")
        _,i,j,*_ = split[0]
        require(i in active and j in active, "split on absent centers")
        diff = [x-y for x,y in zip(LABEL[i],LABEL[j])]
        require(max(map(abs,diff)) <= 1, "not a neighboring pair")
        axes = {("axis",i,j,t) if d == 1 else ("axis",j,i,t)
                for t,d in enumerate(diff) if d}
        cuts = {("cut",a,b,t,s) for _,a,b,t in axes for s in AXES if s != t}
        require(set(split) in (axes,cuts), ("incomplete split",split,axes,cuts))
        verify_disjunction(i,j,split)
        STATS["splits"] += 1
        for term, child in zip(split,node["cases"]):
            check_tree(child,active,allowed | {term})
        return
    require(isinstance(node,list) and node, "empty certificate")
    coeff = [[0]*3 for _ in CELLS]
    total = 0
    for row in node:
        require(isinstance(row,list) and row, "malformed leaf row")
        term, k = parse(row[:-1]), row[-1]
        require(type(k) is int and k > 0, "multiplier must be a positive integer")
        require(term in allowed and term[1] in active and term[2] in active, ("unjustified term",term))
        c, entries = expression(term)
        total += k*c
        for i,t,a in entries:
            coeff[i][t] += k*a
    require(total + sum(max(row) for row in coeff) <= 0, "positive leaf maximum")
    STATS["leaves"] += 1


def comparison_edges(lower, upper):
    """If A+B>1 and A+C≤1, then C<B whenever the participating cells occur."""
    upper_by_mass = defaultdict(set)
    for a,b in upper:
        upper_by_mass[a].add(b)
        upper_by_mass[b].add(a)
    edges = set()
    for u,v in lower:
        for a,b in ((u,v),(v,u)):
            for c in upper_by_mass[a]:
                mask = (1 << a[0]) | (1 << b[0]) | (1 << c[0])
                edges.add((mask,3*c[0]+c[1],3*b[0]+b[1]))
    return sorted(edges)


def has_cycle(absent, edges):
    successors = [[] for _ in range(75)]
    indegree = [0]*75
    for mask,i,j in edges:
        if not (mask & absent):
            successors[i].append(j)
            indegree[j] += 1
    stack = [i for i in range(75) if not indegree[i]]
    removed = 0
    while stack:
        i = stack.pop()
        removed += 1
        for j in successors[i]:
            indegree[j] -= 1
            if not indegree[j]:
                stack.append(j)
    return removed != 75


def main():
    # Within one label, two points differ by plus or minus a difference of
    # simplex masses. The convex squared norm is ≤2 on all nine vertex pairs.
    require(all(sum((int(t==a)-int(t==b))**2 for t in AXES) <= 2
                for a in AXES for b in AXES), "same-label diameter")
    # Upper witness in the same normalization. Omit a corner of the 21-site grid.
    witness = [(a,b,5-a-b) for a in range(6) for b in range(6-a)][1:]
    require(len(witness)==20 and all(min(p)>=0 and sum(p)==5 for p in witness),
            "grid containment")
    require(min(sum((a-b)**2 for a,b in zip(p,q)) for p,q in combinations(witness,2)) == 2,
            "grid separation")
    ordinary, lower, upper = rules()
    edges = comparison_edges(lower,upper)
    symmetries = [[LABEL.index(tuple(l[t] for t in perm)) for l in LABEL]
                  for perm in permutations(AXES)]
    def orbit(missing):
        return {sum(1 << perm[i] for i in missing) for perm in symmetries}
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("certificate.json.gz")
    with gzip.open(path, 'rt', encoding="utf-8") as file:
        trees = json.load(file)
    require(len(trees) == 94, "expected 94 hard orbits")
    covered = set()
    for missing, tree in trees:
        require(len(missing) == len(set(missing)) == 5 and
                all(type(i) is int and i in CELLS for i in missing), "bad absent labels")
        copies = orbit(missing)
        require(covered.isdisjoint(copies), "duplicate certificate orbit")
        check_tree(tree,set(CELLS)-set(missing),ordinary)
        covered.update(copies)
    seen = set(covered)
    for missing in combinations(CELLS,5):
        mask = sum(1 << i for i in missing)
        if mask not in seen:
            require(has_cycle(mask,edges), ("unresolved absent labels",missing))
            seen.update(orbit(missing))
            STATS["cycle_orbits"] += 1
    require(len(seen) == comb(25,5), "incomplete coverage")
    print(json.dumps(dict(STATS, hard_orbits=len(trees), hard_label_sets=len(covered),
                          witness_centers=len(witness),cycle_label_sets=len(seen)-len(covered),
                          total_label_sets=len(seen)), sort_keys=True))


if __name__ == "__main__":
    main()
