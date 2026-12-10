"""Scan every row for a simple ten-point matroid with a Perles deletion (Python 3)."""
import argparse
from hashlib import sha256
from itertools import combinations
import lzma
from pathlib import Path


TRIPLES = sorted(combinations(range(10), 3), key=lambda edge: edge[::-1])
PAIRS = list(combinations(range(10), 2))
CHECKSUM = "5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49"


def collinear_triples(word):
    assert len(word) == len(TRIPLES)
    return {edge for edge, c in zip(TRIPLES, word) if c == "0"}


def matches(core, edges, vertices):
    core_degree = [sum(i in e for e in core) for i in range(9)]
    degrees = {i: sum(i in e for e in edges) for i in vertices}
    if sorted(degrees.values()) != sorted(core_degree):
        return False
    order = sorted(range(9), key=lambda i: core_degree.count(core_degree[i]))
    mapping = {}

    def extend(depth):
        if depth == 9:
            return True
        i = order[depth]
        for j in vertices:
            if j in mapping.values() or degrees[j] != core_degree[i]:
                continue
            if any((tuple(sorted((a, b, i))) in core) !=
                   (tuple(sorted((mapping[a], mapping[b], j))) in edges)
                   for a, b in combinations(mapping, 2)):
                continue
            mapping[i] = j
            if extend(depth + 1):
                return True
            del mapping[i]
        return False

    return extend(0)


def scan(archive):
    data = archive.read_bytes()
    assert sha256(data).hexdigest() == CHECKSUM
    words = lzma.decompress(data).decode('ascii').splitlines()
    assert len(words) == 10037
    core = {e for e in collinear_triples(words[3671]) if 9 not in e}
    assert len(core) == 12
    found = {}
    for row, word in enumerate(words):
        edges = collinear_triples(word)
        if len(edges) < 12:
            continue
        # A dependent pair forms a dependent triple with every third element.
        if any(all(tuple(sorted((i, j, k))) in edges for k in range(10) if k not in (i, j))
               for i, j in PAIRS):
            continue
        for deleted in range(10):
            rest = {e for e in edges if deleted not in e}
            if len(rest) == 12 and matches(core, rest, set(range(10)) - {deleted}):
                found.setdefault(row, []).append(deleted)
    return found


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    result = scan(parser.parse_args().catalogue)
    positive = {3671, 3672, 3674, 3675, 3676, 3677, 3678, 3680, 4412, 4532, 4565,
                4596, 4599, 4600, 4724, 4799, 4821, 4939, 4942, 6787, 6797}
    assert set(result) == positive | {3673, 3679, 6796}
    print('All simple rows with a Perles deletion:', sorted(result))
    print('Rows outside the 21 field-realizable types:', sorted(result.keys()-positive))
