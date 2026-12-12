"""Reproduce the refined t22a local radius. See refine.md."""
import json
from math import ceil

from radius import propose
from stress import matrix


GRID = 1 << 30


def build(witness=None):
    rows = matrix()
    pairs = [k for k in rows if k[0] != "wall"]
    sites = sorted({site for pair in pairs for site in pair})
    slot = {site: 2*k for k, site in enumerate(sites)}
    differences = [(slot[i]+axis, slot[j]+axis)
                   for i, j in pairs for axis in (0, 1)]
    targets = [(k, None) for k in range(40)] + differences
    bounds = [int(k in pairs) for k in rows]
    original = [[float((a.lo+a.hi)/2) for a in row] for row in rows.values()]
    # Each signed target gets nonnegative integer weights / GRID.
    # Store GRID times a rigorous upper bound on the residual 1-norm.
    certs = []
    for i, j in targets:
        mid = [row.copy() for row in original]
        if j is not None:
            for row in mid:
                row[j] += row[i]  # new variable i is old_i - old_j
        for sign in (-1, 1):
            proposal = propose(mid, bounds, i, sign)
            weights = [max(0, round(z*GRID)) for z in proposal]
            if witness is not None:
                witness.append(weights)
            lo = [sign*GRID*(int(k == i)-int(k == j)) for k in range(40)]
            hi = lo.copy()
            for w, row in zip(weights, rows.values()):
                if w:
                    for k, a in enumerate(row):
                        if a.lo or a.hi:
                            lo[k] += w*a.lo
                            hi[k] += w*a.hi
            err = ceil(sum(max(abs(l), abs(h)) for l, h in zip(lo, hi)))
            by_key = dict(zip(rows, weights))
            certs.append((err, [(k, by_key[p]) for k, p in enumerate(pairs)
                                if by_key[p]]))
    return certs, differences


def verify_at(den, certs, differences, steps=100):
    # Every entry is an upper bound in units of 1/GRID. Signed bounds
    # may be truncated below at zero, sacrificing only sharpness.
    upper = [GRID]*80 + [2*GRID]*(2*len(differences))
    for step in range(1, steps+1):
        sizes = []
        for k, (i, j) in enumerate(differences):
            neg = min(upper[80+2*k], upper[2*j+1]+upper[2*i])
            pos = min(upper[81+2*k], upper[2*i+1]+upper[2*j])
            sizes.append(max(neg, pos)**2)
        costs = [x+y for x, y in zip(sizes[::2], sizes[1::2])]
        divisor = 2*den*GRID**2
        updated = []
        for old, (err, weights) in zip(upper, certs):
            total = sum(w*costs[k] for k, w in weights)
            updated.append(min(old, err+(total+divisor-1)//divisor))
        if max(updated[:80]) < GRID:
            return step
        if updated == upper:
            break
        upper = updated
    return None


def verify(witness=None):
    certs, differences = build(witness)
    lo, hi = 0, 155
    if not verify_at(hi, certs, differences):
        raise ValueError("could not recover baseline")
    while hi-lo > 1:
        mid = (hi+lo)//2
        if verify_at(mid, certs, differences):
            hi = mid
        else:
            lo = mid
    return dict(radius_closed=f"1/{hi}", sweeps=verify_at(hi, certs, differences),
                signed_certificates=len(certs), grid=GRID)


if __name__ == "__main__":
    import sys
    witness=[]
    answer=verify(witness)
    print(json.dumps(answer,indent=2))
    if len(sys.argv)>1:
        from pathlib import Path
        den=int(answer['radius_closed'].split('/')[1])
        table=dict(denominator=den,scale=GRID,rows=witness)
        Path(sys.argv[1]).write_bytes((json.dumps(table,separators=(',',':'))+'\n').encode())
