"""Count nine-cell hitting sets of forbidden supports on 36 labeled cells."""

from math import comb

CELL_COUNT = 36
HOLE_COUNT = 9
ALL_CELLS = (1 << CELL_COUNT) - 1


def _minimal_supports(masks):
    """Drop duplicates and supersets of any retained support."""
    ordered = set()
    for mask in masks:
        if not isinstance(mask, int) or mask < 0 or mask > ALL_CELLS:
            raise ValueError(f"not a 36-bit support: {mask!r}")
        # A support with fewer than nine cells outside it is hit by every
        # possible nine-hole choice.
        if (ALL_CELLS ^ mask).bit_count() >= HOLE_COUNT:
            ordered.add(mask)

    # Incidence sets are Python integers indexed by retained support number.
    # A previous support lies inside the candidate iff no outside cell hits it.
    containing = [0] * CELL_COUNT
    retained = []
    previous = 0
    for mask in sorted(ordered, key=lambda x: (x.bit_count(), x)):
        candidates = previous
        outside = ALL_CELLS ^ mask
        while candidates and outside:
            cell = outside & -outside
            candidates &= ~containing[cell.bit_length() - 1]
            outside ^= cell
        if candidates:
            continue
        index = 1 << len(retained)
        retained.append(mask)
        previous |= index
        cells = mask
        while cells:
            cell = cells & -cells
            containing[cell.bit_length() - 1] |= index
            cells ^= cell
    return retained, containing, previous


def uncovered(masks):
    """Return (count, example) for nine holes meeting every supplied mask.

    The example is a 36-bit integer with nine set bits, or None if count is
    zero. Cell numbering is opaque here. No geometric assumptions are used.
    """
    supports, containing, all_supports = _minimal_supports(masks)
    if supports and supports[0] == 0:
        return 0, None

    # In each search state, unhit has one bit per support still requiring a
    # hole. Intersecting it with misses[i] chooses cell i as a hole.
    misses = [all_supports ^ entries for entries in containing]
    # Branch on frequently useful cells first. Changing their order changes
    # the disjoint partition of the search, never the number of completions.
    order = sorted(range(CELL_COUNT), key=lambda i: (-containing[i].bit_count(), i))
    branches = [tuple((1 << i, misses[i]) for i in order if mask >> i & 1)
                for mask in supports]
    witness = None

    def visit(available, need, unhit, chosen):
        nonlocal witness
        if not unhit:
            free = available.bit_count()
            if free < need:
                return 0
            if witness is None:
                extra = 0
                remaining = available
                for _ in range(need):
                    cell = remaining & -remaining
                    extra |= cell
                    remaining ^= cell
                witness = chosen | extra
            return comb(free, need)

        # The lowest-index unhit support has minimum original size. Every
        # completion must pick a cell from it; a branch owns completions
        # whose FIRST available hole in this support is its chosen cell.
        first = (unhit & -unhit).bit_length() - 1
        if not supports[first] & available:
            return 0
        total = 0
        if need == 1:
            for cell, missed_by_cell in branches[first]:
                if cell & available and not (unhit & missed_by_cell):
                    total += 1
                    if witness is None:
                        witness = chosen | cell
            return total

        for cell, missed_by_cell in branches[first]:
            if cell & available:
                available ^= cell
                if available.bit_count() < need - 1:
                    break
                total += visit(available, need - 1, unhit & missed_by_cell, chosen | cell)
        return total

    count = visit(ALL_CELLS, HOLE_COUNT, all_supports, 0)
    return count, witness
