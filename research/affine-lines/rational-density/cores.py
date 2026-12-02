"""Exhaust every possible unpeelable core, using only the Python standard library."""
from itertools import combinations
from pathlib import Path
import json


def pairs(block):
    return frozenset(combinations(sorted(block), 2))


def systems(n, leave):
    available = pairs(range(n)) - leave
    triples = [t for t in combinations(range(n), 3) if pairs(t) <= available]
    choices = {p: [(t, pairs(t)) for t in triples if set(p) <= set(t)] for p in available}

    def cover(rest, selected):
        if not rest:
            yield frozenset(selected)
            return
        pivot = min(rest)
        for t, edges in choices[pivot]:
            if edges <= rest:
                yield from cover(rest-edges, selected + [t])

    yield from cover(available, [])


def matches(n, blocks, target):
    """Find a bijection of point labels preserving all blocks."""
    def incidence(triples):
        return {p: {k for t in triples if set(p) <= set(t) for k in t if k not in p}
                for p in pairs(range(n))}
    left, right = incidence(blocks), incidence(target)

    def extend(image):
        i = len(image)
        if i == n:
            return True
        for b in range(n):
            if b in image:
                continue
            for j, v in enumerate(image):
                p = (j, i)
                q = tuple(sorted((v, b)))
                if bool(left[p]) != bool(right[q]):
                    break
                if any((k in left[p]) != (c in right[q]) for k, c in enumerate(image)):
                    break
            else:
                if extend(image + (b,)):
                    return True
        return False
    return extend(())


def cycles(lengths):
    edges = set()
    start = 0
    for m in lengths:
        edges.update(tuple(sorted((start+i, start+(i+1) % m))) for i in range(m))
        start += m
    return frozenset(edges)


def verify():
    fano = [(0,1,4),(2,3,4),(0,2,5),(1,3,5),(1,2,6),(0,3,6),(4,5,6)]
    eight = [(0,2,4),(0,3,6),(0,5,7),(1,2,7),(1,3,5),(1,4,6),(2,5,6),(3,4,7)]
    nine = json.loads((Path(__file__).parent/'nine-cores.json').read_text())
    catalog = {7:[fano],8:[eight],9:nine}
    leaves = {7:[set()], 8:[{(0,1),(2,3),(4,5),(6,7)}],
              9:[cycles(partition) for partition in [(9,), (6,3), (5,4), (3,3,3)]]}
    result = {}
    for n, representatives in catalog.items():
        reps = [frozenset(tuple(sorted(t)) for t in rep) for rep in representatives]
        assert all(not matches(n, a, b) for a,b in combinations(reps,2))
        counts = [0 for rep in reps]
        by_leave = []
        for leave in leaves[n]:
            count = 0
            for blocks in systems(n, leave):
                candidates = [i for i, rep in enumerate(reps) if matches(n, blocks, rep)]
                assert len(candidates) == 1, (n, blocks, candidates)
                counts[candidates[0]] += 1
                count += 1
            by_leave.append(count)
        assert all(counts)
        result[n] = dict(by_core=counts, by_fixed_leave=by_leave)
    return result

if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
