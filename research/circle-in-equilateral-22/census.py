"""Census of 22 occupied cells containing one entire reference 20-cell frame.

Replay:   python -B census.py census.json   (stdlib, no DLLs)

Each archived contradiction is independently replayed on its own support.
Axis permutations preserve the board, corner condition and squared distance;
an impossible support excludes every occupied superset. The remaining masks
must have explicit placements in the reference-size triangle. This does not
classify the geometry inside a surviving mask or exclude a strict improvement
there. The three corner points are fixed; other frame cells are required to
be occupied, but their points are not assumed to be the original frame.
"""

import argparse
import json
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

import boundary
import check22
import zones


def require(test, message):
    if not test:
        raise ValueError(message)


def mask(ids):
    return sum(1 << i for i in ids)


def image(m, perm):
    return mask(perm[i] for i in range(36) if (m >> i) & 1)


def domain():
    cells = zones.CELLS
    require(len(set(cells)) == 36 and zones.S == check22.S and zones.R == check22.R,
            "grid mismatch")
    group = {}
    for axes in permutations(range(3)):
        perm = tuple(cells.index(tuple(c[k] for k in axes)) for c in cells)
        require(sorted(perm) == list(range(36)) and
                image(check22.CORNER_MASK, perm) == check22.CORNER_MASK, "invalid board symmetry")
        group[axes] = perm
    # Verify the indexing actually agrees with the independent checker's
    # initial boxes, including its three fixed point constraints.
    initial = check22.initial_boxes((1 << 36)-1)
    for axes, perm in group.items():
        for i, b in initial.items():
            require(tuple(b[k] for k in axes)+tuple(b[k+3] for k in axes) == initial[perm[i]],
                    "symmetry does not preserve the checked boxes")
    frames = {axes: mask(template) for axes, template in zones.templates()}
    base = frames[(0, 1, 2)]
    require(set(frames) == set(group) and
            all(image(base, g) == frames[axes] for axes, g in group.items()), "frame orbit mismatch")
    by_frame = {}
    for frame in sorted(set(frames.values())):
        require(frame.bit_count() == 20 and frame & check22.CORNER_MASK == check22.CORNER_MASK,
                "incorrect frame population")
        free = [i for i in range(36) if not frame >> i & 1]
        by_frame[frame] = {frame | mask(pair) for pair in combinations(free, 2)}
        require(len(by_frame[frame]) == 120, "unexpected size of orientation census")
    all_masks = set.union(*by_frame.values())
    base_images = {image(m, g) for m in by_frame[base] for g in group.values()}
    require(len(by_frame) == 3 and len(all_masks) == 360 and base_images == all_masks,
            "orientation reduction failed")
    return tuple(group.values()), by_frame, all_masks


def witnesses(group, universe):
    """Derive the full masks from actual points, independently of the search."""
    a, _, H, _, _, _, sites, _, _ = boundary.frame()
    sites[3] = (boundary.ONE, H-Fraction(1, 4))
    sites[5] = boundary.reflect(sites[3])
    length = 4+2*a
    require(check22.V*length*length < check22.S**2 < (check22.V+1)*length*length,
            "grid-scale threshold does not match the witness")
    for i, j in combinations(sites, 2):
        require(boundary.dist2(sites[i], sites[j]) >= 1, f"witness overlaps at {i,j}")
    start = check22.initial_boxes((1 << 36)-1)
    used = set()
    for i, (x, y) in sites.items():
        # x=0 on the vertical through site 14, left base corner at x=-a.
        height = y/boundary.R3
        physical = (2*height, a+x-height, 4+a-x-height)
        require(sum(physical) == length and min(physical) >= 0, f"witness wall at {i}")
        q = tuple(t*check22.S/length for t in physical)
        matches = [j for j, b in start.items() if all(b[k] <= q[k] <= b[k+3] for k in range(3))]
        require(len(matches) == 1 and matches[0] not in used, f"ambiguous or repeated label for {i}")
        used.add(matches[0])
    full = {image(mask(used), g) for g in group}
    require(full <= universe, "witness falls outside the census")
    return full


def covered(m, supports):
    return any(s & m == s for s in supports)


def verify(archive):
    require(isinstance(archive, dict) and set(archive) == {"version", "V", "proofs"} and
            type(archive["version"]) is int and archive["version"] == 1 and
            type(archive["V"]) is int and archive["V"] == check22.V and
            isinstance(archive["proofs"], list), "unknown or malformed census archive")
    group, frames, universe = domain()
    supports = set()
    for core, ops in archive["proofs"]:
        require(type(core) is int and any(core & m == core for m in universe), "irrelevant support")
        require(isinstance(ops, list), "invalid propagation proof")
        check22.replay(core, ops)
        supports.update(image(core, g) for g in group)
    survivors = {m for m in universe if not covered(m, supports)}
    attained = witnesses(group, universe)
    require(not (attained-survivors), f"witness excluded: {sorted(attained-survivors)}")
    require(not (survivors-attained), f"uncertified masks: {sorted(survivors-attained)}")
    return {"masks": len(universe), "representatives": len({min(image(m,g) for g in group)
                                                            for m in universe}),
            "archived_proofs": len(archive["proofs"]), "excluded": len(universe-survivors),
            "survivors": sorted(survivors), "by_frame": {
                frame: [{"mask": m, "extra_cells": [i for i in range(36) if (m^frame) >> i & 1]}
                        for m in sorted(cases & survivors)] for frame, cases in frames.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(json.loads(args.archive.read_bytes())), indent=2))
