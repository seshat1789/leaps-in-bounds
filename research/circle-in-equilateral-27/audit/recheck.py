"""Audit only the eight XZ files, without importing either original proof program."""
from pathlib import Path
import json
import lzma
import sys
import time

from geometry import check, constructions, prove_cycle, validate_clause, pair_rule, distance_rule
from trees import audit_trees, STATS
from coverage import coverage


def run(directory, omit_check=False):
    start = time.monotonic()
    files = sorted(Path(directory).glob("certificate-*.jsonl.xz"))
    check(len(files)==8, "eight parts required")
    constructions()
    cycles = None
    for path in files:
        with lzma.open(path, 'rb') as src:
            header = json.loads(src.readline())
        check(isinstance(header,list) and all(type(m) is int for m in header), "cycle header")
        if cycles is None:
            cycles = header
        check(cycles==header, "cycle headers differ")
    supports = [prove_cycle(mask) for mask in cycles]
    print('independently proved cycles', len(supports), flush=True)
    for k,support in audit_trees(files,validate_clause):
        supports.append((k,support))
        if STATS['trees_6'] in (5000,10000,15000,18000,18530):
            print('trees',dict(STATS),round(time.monotonic()-start,1),flush=True)
    print('trees complete',dict(STATS),round(time.monotonic()-start,1),flush=True)
    result = coverage(supports)
    result.update(cycle_records=len(cycles), **STATS)
    result['pair_tests'] = pair_rule.cache_info().currsize
    result['polygon_tests'] = distance_rule.cache_info().currsize
    print(json.dumps(result,sort_keys=True),flush=True)
    check(result['uncovered']==0, "coverage incomplete")
    if omit_check:
        sample = coverage(supports[:-1])
        print("Without the last tree:", json.dumps(sample, sort_keys=True), flush=True)
        check(sample['uncovered']==3, "unexpected count after deleting one tree")
        result['without_last_tree'] = sample
    print("Independently checked every selection in", round(time.monotonic()-start,1),"seconds")
    return result


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--omit-check", action="store_true",
                        help="also drop the last proof and recount the three gaps")
    args = parser.parse_args()
    run(args.directory, args.omit_check)
