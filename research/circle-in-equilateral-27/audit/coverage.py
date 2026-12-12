"""Independent embedding and fixed-half enumeration for the 27-disk certificate."""

from itertools import combinations, permutations
from math import comb


def _triples(total):
    for a in range(total + 1):
        for b in range(total - a + 1):
            yield (a, b, total - a - b)


def _labels(k):
    return list(_triples(k - 1)) + list(_triples(k - 2))


def _embed(supports):
    boards = {k: _labels(k) for k in (5, 6)}
    target = boards[6]
    target_id = {u: i for i, u in enumerate(target)}
    axis_maps = [
        [1 << target_id[tuple(u[j] for j in perm)] for u in target]
        for perm in permutations(range(3))
    ]
    embedded = set()
    for k, indices in supports:
        cells = [boards[k][i] for i in indices]
        if not cells or len(set(indices)) != len(indices):
            raise ValueError("empty or duplicated support")
        for sign in (1, -1):
            signed = [tuple(sign * x for x in cell) for cell in cells]
            minima = tuple(map(min, zip(*signed)))
            normalized = [(a - minima[0], b - minima[1], c - minima[2])
                          for a, b, c in signed]
            # p' = p + w or p' = -p + (1,1,1) + w. Enforce sum(p')=6.
            shift_sum = 6 - k if sign == 1 else 6 + k - 3
            for dx, dy, dz in _triples(shift_sum + sum(minima)):
                ids = [target_id[a + dx, b + dy, c + dz] for a, b, c in normalized]
                identity = sum(1 << i for i in ids)
                if identity not in embedded:
                    embedded.update(sum(axis[i] for i in ids) for axis in axis_maps)
    return embedded


def _compatibility_tables(supports):
    """Each bit names a support. Table entries select supports avoiding six omissions bits."""
    n = len(supports)
    size = (n + 7) // 8
    columns = [bytearray(size) for _ in range(36)]
    for i, mask in enumerate(supports):
        while mask:
            bit = mask & -mask
            columns[bit.bit_length() - 1][i // 8] |= 1 << (i % 8)
            mask ^= bit
    universe = (1 << n) - 1
    avoids = [universe ^ int.from_bytes(column, 'little') for column in columns]
    tables = []
    for offset in range(0, 36, 6):
        table = [universe]
        for cell in range(offset, offset + 6):
            table += [entry & avoids[cell] for entry in table]
        tables.append(table)
    return tables


def _compatible(half, tables):
    return tables[0][half & 63] & tables[1][(half >> 6) & 63] & tables[2][half >> 12]


def _halves(weight, tables):
    for cells in combinations(range(18), weight):
        mask = sum(1 << cell for cell in cells)
        yield mask, _compatible(mask, tables)


def coverage(supports):
    """Count nine-cell omission sets hitting all embedded forbidden supports."""
    embedded = sorted(_embed(supports), key=lambda mask: (mask.bit_count(), mask))
    if not embedded:
        return dict(embedded_supports=0, uncovered=comb(36, 9), first_missing_mask=511)
    # A surviving support among the shortest excludes the choice immediately.
    # Remaining choices undergo exactly the same test using all supports.
    short = _compatibility_tables(embedded[:1402])
    full = _compatibility_tables(embedded) if len(embedded) > 1402 else None
    uncovered = 0
    first = None
    for left_weight in range(10):
        right = list(_halves(9 - left_weight, short[3:]))
        if full:
            # Materialize only the large right-hand vectors actually needed.
            # Bound their memory by splitting the fixed right-hand ordering into batches.
            block_size = 512
        else:
            block_size = len(right)
        left = list(_halves(left_weight, short[:3]))
        for start in range(0, len(right), block_size):
            block = right[start:start + block_size]
            cache = {}
            for lm, left_short in left:
                left_full = None
                for rm, right_short in block:
                    if left_short & right_short:
                        continue
                    if full:
                        if left_full is None:
                            left_full = _compatible(lm, full[:3])
                        if rm not in cache:
                            cache[rm] = _compatible(rm, full[3:])
                        if left_full & cache[rm]:
                            continue
                    uncovered += 1
                    if first is None:
                        first = lm | (rm << 18)
    return dict(embedded_supports=len(embedded), uncovered=uncovered, first_missing_mask=first)
