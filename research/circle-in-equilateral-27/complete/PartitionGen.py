"""Generate a first-hit proof program for nine absent cells on the 36-cell board.

Example:
    python PartitionGen.py possible.json -o coverage.jsonl
    python PartitionGen.py possible.json --stats-only --two-limit 0

Inputs are JSON arrays of already embedded integer support masks. The output
is postorder JSONL. Every line is [tag, p, a, k, ...], where p is the set of
chosen holes, a the remaining available choices and k the number still needed.
Record IDs are zero-based line numbers. The final line proves the initial state.

    0, witness                    missed: witness misses both p and a
    1, witness                    zero: k=0 and witness misses p
    2, witness, j0, ref0, ...     first-hit split; remove earlier j's from a
    3, witness, ...               one: a intersected with all witnesses is empty
    4, witness, ...               two: the witnesses exclude every pair in a*a
    5                             too few: popcount(a)<k

Every witness is the actual mask whose Blocked theorem must be provided.
No registry lookup, Python calculation or table of omitted cases is trusted.
Reports on stderr give counts and processing time; --metrics saves the report.
"""

import argparse
from collections import Counter, OrderedDict
from functools import lru_cache
import glob
import json
import os
from pathlib import Path
import sys
import tempfile
import time


WIDTH = 36
FULL = (1 << WIDTH) - 1
HOLES = 9


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def small_sample(mask, count):
    for cell in bits(mask):
        yield cell
        count -= 1
        if not count:
            break


def square(mask):
    """Bit 36*i+j represents the ordered pair (i,j), including diagonals."""
    return sum(mask << (WIDTH*i) for i in bits(mask))


class Uncovered(ValueError):
    def __init__(self, mask):
        super().__init__(f"Nine-hole hitting set found: {mask:#x} {list(bits(mask))}")
        self.mask = mask


class Supports:
    def __init__(self, masks, minimize):
        unique = set()
        for mask in masks:
            if type(mask) is not int or not 0 <= mask <= FULL:
                raise ValueError(f"Expected a 36-bit integer support, got {mask!r}")
            unique.add(mask)
        self.input_count = len(unique)
        self.masks = []
        containing = [0]*WIDTH
        all_ids = 0
        for mask in sorted(unique, key=lambda m: (m.bit_count(), m)):
            if WIDTH - mask.bit_count() < HOLES:
                continue
            if minimize:
                # An earlier subset can meet no cell outside this mask.
                contained = all_ids
                for j in bits(FULL ^ mask):
                    contained &= ~containing[j]
                    if not contained:
                        break
                if contained:
                    continue
            index_bit = 1 << len(self.masks)
            self.masks.append(mask)
            all_ids |= index_bit
            for j in bits(mask):
                containing[j] |= index_bit
        self.all_ids = all_ids
        self.misses = [all_ids ^ hits for hits in containing]
        self.order = sorted(range(WIDTH), key=lambda j: (-containing[j].bit_count(), j))


class Generator:
    def __init__(self, supports, output, sample, one_limit, two_limit, cache_size):
        self.s = supports
        self.output = output
        self.sample = sample
        self.limits = {1: one_limit, 2: two_limit}
        self.cache_size = cache_size
        self.memo = OrderedDict()
        self.excluded_square = lru_cache(maxsize=8192)(lambda mask: square(FULL ^ mask))
        self.counts = Counter()
        self.by_depth = Counter()
        self.used = set()
        self.records = 0

    def emit(self, tag, p, a, k, payload):
        ref = self.records
        self.records += 1
        self.counts[("missed", "zero", "node", "one", "two", "few")[tag]] += 1
        self.by_depth[HOLES-k] += 1
        if self.output is not None:
            self.output.write(json.dumps([tag,p,a,k,*payload], separators=(",",":")) + "\n")
        return ref

    def terminal(self, a, k, unhit, first):
        """Greedily cover live candidates, each witness deleting at least one."""
        limit = self.limits[k]
        residual = a if k == 1 else square(a)
        chosen = []
        while residual:
            if len(chosen) >= limit:
                return None
            pos = (residual & -residual).bit_length() - 1
            if k == 1:
                eligible = unhit & self.s.misses[pos]
            else:
                i,j = divmod(pos, WIDTH)
                eligible = unhit & self.s.misses[i] & self.s.misses[j]
            if not eligible:
                return None
            def deleted(mask):
                return FULL ^ mask if k == 1 else self.excluded_square(mask)
            candidates = [self.s.masks[t] for t in small_sample(eligible, self.sample)]
            # The split witness is already looked up and can beat the constrained sample.
            if not chosen:
                candidates.append(first)
            best = max(candidates, key=lambda mask: (residual & deleted(mask)).bit_count())
            cover = deleted(best)
            chosen.append((best, cover))
            residual &= ~cover
        # A later witness may subsume an earlier one's contribution.
        target = a if k == 1 else square(a)
        suffix = [0] * (len(chosen)+1)
        for t in range(len(chosen)-1,-1,-1):
            suffix[t] = suffix[t+1] | chosen[t][1]
        retained = []
        prefix = 0
        for t,(mask,cover) in enumerate(chosen):
            if target & ~(prefix | suffix[t+1]):
                retained.append(mask)
                prefix |= cover
        return retained

    def visit(self, p, a, k, unhit):
        key = (p,a,k)
        if self.cache_size and key in self.memo:
            self.counts["shared_references"] += 1
            self.memo.move_to_end(key)
            return self.memo[key]
        result = self.expand(p,a,k,unhit)
        if self.cache_size:
            self.memo[key] = result
            if len(self.memo) > self.cache_size:
                self.memo.popitem(last=False)
        return result

    def expand(self, p, a, k, unhit):
        if a.bit_count() < k:
            return self.emit(5,p,a,k,[])
        if not unhit:
            hole_mask = p
            for j in bits(a):
                if hole_mask.bit_count() == HOLES:
                    break
                hole_mask |= 1 << j
            raise Uncovered(hole_mask)
        candidates = (self.s.masks[t] for t in small_sample(unhit,self.sample))
        pivot = min(candidates, key=lambda mask: (a & mask).bit_count())
        residual = a & pivot
        if not k or not residual:
            self.used.add(pivot)
            return self.emit(1 if not k else 0,p,a,k,[pivot])
        if k in self.limits and self.limits[k]:
            witnesses = self.terminal(a,k,unhit,pivot)
            if witnesses is not None:
                self.used.update(witnesses)
                self.counts[f"terminal_{k}_witnesses"] += len(witnesses)
                if k == 2:
                    self.counts["terminal_2_row_steps_bound"] += a.bit_count()*len(witnesses)
                return self.emit(k+2,p,a,k,witnesses)
        self.used.add(pivot)
        children = [pivot]
        available = a
        for j in self.s.order:
            bit = 1 << j
            if residual & bit:
                available ^= bit
                ref = self.visit(p|bit, available, k-1, unhit & self.s.misses[j])
                children.extend((j,ref))
                self.counts["child_references"] += 1
        return self.emit(2,p,a,k,children)


def read_masks(patterns):
    for pattern in patterns:
        paths = [pattern] if Path(pattern).is_file() else sorted(glob.glob(pattern))
        if not paths:
            raise ValueError(f"No input matched {pattern!r}")
        for path in paths:
            with open(path, encoding="utf-8-sig") as source:
                values = json.load(source)
            if not isinstance(values,list):
                raise ValueError(f"{path}: expected a JSON list of integer masks")
            yield from values


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inputs",nargs="+",help="JSON arrays of masks or quoted glob patterns")
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("-o","--output",type=Path)
    destination.add_argument("--stats-only",action="store_true")
    parser.add_argument("--metrics",type=Path)
    parser.add_argument("--witnesses",type=Path,help="write sorted masks actually used")
    parser.add_argument("--sample",type=int,default=5,help="support candidates sampled per choice")
    parser.add_argument("--one-limit",type=int,default=12,help="maximum greedy witnesses; 0 disables")
    parser.add_argument("--two-limit",type=int,default=6,help="maximum greedy witnesses; 0 disables")
    parser.add_argument("--cache-size",type=int,default=4096,help="maximum memoized states")
    parser.add_argument("--keep-supersets",action="store_true")
    parser.add_argument("--chosen",type=lambda s:int(s,0),default=0,help="initial holes for a pilot")
    parser.add_argument("--available",type=lambda s:int(s,0),help="remaining candidates for a pilot")
    args = parser.parse_args()
    if args.sample < 1 or min(args.one_limit,args.two_limit,args.cache_size) < 0:
        parser.error("sample must be positive and limits nonnegative")
    p = args.chosen
    a = FULL ^ p if args.available is None else args.available
    if not (0 <= p <= FULL and 0 <= a <= FULL) or p&a or p.bit_count() > HOLES:
        parser.error("chosen and available must be disjoint board masks, with at most nine chosen")
    start = time.monotonic()
    supports = Supports(read_masks(args.inputs), not args.keep_supersets)
    unhit = supports.all_ids
    for j in bits(p):
        unhit &= supports.misses[j]
    stream = None
    temp = None
    try:
        if args.output:
            stream = tempfile.NamedTemporaryFile(mode="w",encoding="ascii",newline="\n",
                dir=args.output.parent,delete=False)
            temp = Path(stream.name)
        gen = Generator(supports,stream,args.sample,args.one_limit,args.two_limit,args.cache_size)
        root = gen.visit(p,a,HOLES-p.bit_count(),unhit)
        if stream is not None:
            stream.close()
            os.replace(temp,args.output)
            temp = None
    finally:
        if stream is not None:
            stream.close()
        if temp is not None:
            temp.unlink(missing_ok=True)
    stats = dict(input_masks=supports.input_count, retained_masks=len(supports.masks),
        witness_masks=len(gen.used), root=root, records=gen.records, counts=dict(gen.counts),
        by_depth=dict(gen.by_depth), seconds=round(time.monotonic()-start,3))
    if args.output:
        stats["bytes"] = args.output.stat().st_size
    print(json.dumps(stats,sort_keys=True),file=sys.stderr)
    if args.metrics:
        args.metrics.write_text(json.dumps(stats,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    if args.witnesses:
        args.witnesses.write_text(json.dumps(sorted(gen.used))+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
