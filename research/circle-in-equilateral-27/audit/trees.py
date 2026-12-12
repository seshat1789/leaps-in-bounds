"""Replay the local exclusion trees independently, using physical cell vertices.

audit_trees yields proved supports. STATS describes the most recent replay
and is updated as the generator advances. The caller verifies the cycle
header separately and supplies the geometric disjunction checker.
"""

import json
import lzma
from collections import Counter
from functools import lru_cache


STATS = Counter()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def index(value, count):
    require(type(value) is int and 0 <= value < count, "invalid index")
    return value


@lru_cache(maxsize=2)
def board(k):
    cells = []
    for level in (k - 1, k - 2):
        for a in range(level + 1):
            for b in range(level - a + 1):
                u = (a, b, level - a - b)
                upright = level == k - 1
                vertices = tuple(
                    tuple(n + int((t == v) == upright) for t, n in enumerate(u))
                    for v in range(3)
                )
                cells.append((u, upright, vertices))
    return cells


@lru_cache(maxsize=65536)
def contribution(k, term):
    """Return constant and two local affine parts sampled at three vertices.

    Shift the first vertex value of each local part into the constant.
    A part then has vertex values (0, delta1, delta2), which add entrywise.
    """
    cells = board(k)
    require(len(term) in (4, 5), "invalid term")
    name, i, j, t, *tail = term
    require(name in ("axis", "cut", "sharp", "turn"), "unknown test")
    require((name == "axis") == (len(tail) == 0), "wrong term arity")
    index(i, len(cells))
    index(j, len(cells))
    require(i != j, "term must involve two cells")
    index(t, 3)
    s = index(tail[0], 3) if tail else t
    if name == "turn":
        constant = 1
        parts = []
        for cell, coordinate in ((i, t), (j, s)):
            u, upright, vertices = cells[cell]
            parts.append(tuple(
                -(p[coordinate] - u[coordinate] if upright
                  else u[coordinate] + 1 - p[coordinate])
                for p in vertices
            ))
    else:
        require(name == "axis" or t != s, "coincident distance coordinates")
        major, minor = {"axis": (1, 0), "cut": (4, 1), "sharp": (15, 4)}[name]
        constant = -major
        parts = [
            tuple(sign * (major * p[t] + minor * p[s]) for p in cells[cell][2])
            for cell, sign in ((i, 1), (j, -1))
        ]
    left, right = parts
    return (constant + left[0] + right[0], i, left[1] - left[0], left[2] - left[0],
            j, right[1] - right[0], right[2] - right[0])


def audit_trees(paths, validate_clause):
    STATS.clear()
    proved_clauses = set()

    def clause(k, terms):
        key = (k, terms)
        if key not in proved_clauses:
            validate_clause(k, terms)
            proved_clauses.add(key)
            STATS["distinct_clauses"] += 1

    for path in paths:
        terms, splits = [], []
        with lzma.open(path, "rb") as stream:
            require(bool(stream.readline()), "missing cycle header")
            for line_number, line in enumerate(stream, 2):
                try:
                    k, support, more_terms, more_splits, leaves, root = json.loads(line)
                    require(type(k) is int and k in (5, 6), "unsupported board")
                    require(isinstance(support, list) and support, "empty or invalid support")
                    for cell in support:
                        index(cell, k * k)
                    require(support == sorted(set(support)), "support not strictly sorted")
                    require(isinstance(more_terms, list) and isinstance(more_splits, list),
                            "malformed incremental tables")
                    for raw in more_terms:
                        require(isinstance(raw, list) and raw and type(raw[0]) is str
                                and all(type(value) is int for value in raw[1:]),
                                "malformed term")
                        term = tuple(raw)
                        contribution(k, term)
                        terms.append(term)
                    for split in more_splits:
                        require(isinstance(split, list) and split, "empty or invalid split")
                        splits.append(tuple(index(n, len(terms)) for n in split))
                    check_record(k, set(support), terms, splits, leaves, root, clause)
                except (ValueError, TypeError, IndexError, KeyError) as error:
                    raise ValueError(f"{path}, line {line_number}: {error}") from error
                STATS[f"trees_{k}"] += 1
                yield k, tuple(support)


def check_record(k, support, terms, splits, leaves, root, clause):
    require(isinstance(leaves, list), "malformed leaf table")
    physical = {}
    checked_splits = {}
    local_singletons = set()
    leaf_terms = [None] * len(leaves)
    assumptions = set()

    def used(n):
        if n not in physical:
            term = terms[n]
            require(term[1] in support and term[2] in support, "cell outside support")
            physical[n] = contribution(k, term)
        return physical[n]

    def prove_dual(row):
        require(isinstance(row, list) and row and len(row) % 2 == 0, "malformed dual")
        half = len(row) // 2
        ids = tuple(index(n, len(terms)) for n in row[:half])
        first = [0] * (k * k)
        second = first.copy()
        constant = 0
        for n, weight in zip(ids, row[half:]):
            require(type(weight) is int and weight > 0, "invalid dual multiplier")
            base, i, a, b, j, c, d = used(n)
            constant += weight * base
            first[i] += weight * a
            second[i] += weight * b
            first[j] += weight * c
            second[j] += weight * d
        maximum = constant + sum(max(0, first[i], second[i]) for i in support)
        require(maximum <= 0, "positive upper bound in dual")
        STATS["distinct_leaves"] += 1
        return frozenset(ids)

    def walk(node):
        if type(node) is int:
            ref = index(node, len(leaves))
            needed = leaf_terms[ref]
            if needed is None:
                needed = leaf_terms[ref] = prove_dual(leaves[ref])
            for n in needed - assumptions - local_singletons:
                clause(k, (terms[n],))
                local_singletons.add(n)
            STATS["leaf_occurrences"] += 1
            return
        require(isinstance(node, list) and node, "invalid node")
        ref = index(node[0], len(splits))
        if ref not in checked_splits:
            ids = splits[ref]
            for n in ids:
                used(n)
            alternatives = tuple(terms[n] for n in ids)
            pair = frozenset(alternatives[0][1:3])
            require(all(frozenset(t[1:3]) == pair for t in alternatives), "mixed split pairs")
            clause(k, alternatives)
            checked_splits[ref] = ids
        ids = checked_splits[ref]
        require(len(node) == len(ids) + 1, "wrong branch count")
        STATS["internal_nodes"] += 1
        for n, child in zip(ids, node[1:]):
            if n in assumptions:
                walk(child)
            else:
                assumptions.add(n)
                walk(child)
                assumptions.remove(n)

    walk(root)
    require(all(row is not None for row in leaf_terms), "unreferenced leaf row")
