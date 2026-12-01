"""Reproduce the realizable lower bounds from the three FMM archives."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

from paired import pair, check_hash
from combine_bounds import aggregate

HERE = Path(__file__).resolve().parent
PAIRED = '6f86af05d7b635dab455052f0e261ff10325d22e788670a24bc79c6ff0678cc0'
EXTRAS = 'c80ae45f257c73055ef5b2400297352e9dec4e8ec8f6210d66393a1b822ec2b8'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('positive','negative','matrices','generator','cache'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--counter',default=['dotnet','run','--configuration','Release','--project',str(HERE),'--'],
                   nargs='+',help='command for the compiled four-realization secant sweep')
    args = p.parse_args()
    cache = args.cache.resolve()
    cache.mkdir(exist_ok=True, parents=True)
    # This pinned sibling package checks the original three archive hashes
    # and all four underlying incidence and group-order tables.
    old = HERE.parent / 'affine_line_bounds/nine_lines.py'
    subprocess.run([sys.executable,old,args.positive,args.negative,args.matrices,cache],check=True)
    parents = cache / 'positive.txt'
    with ZipFile(args.positive) as archive:
        member, = archive.namelist()
        parents.write_bytes(archive.read(member))
    pairs, extra = cache/'paired.txt', cache/'extra.txt'
    if not pairs.exists():
        pair(parents,args.matrices,args.generator,pairs)
    check_hash(pairs,PAIRED)
    if not extra.exists():
        subprocess.run([sys.executable,HERE/'export_extras.py',pairs,extra],check=True)
    check_hash(extra,EXTRAS)
    histogram = cache/'four-realizations.txt'
    if not histogram.exists():
        subprocess.run([*args.counter,pairs,extra,histogram],check=True)
    result = aggregate(cache,parents,histogram)
    expected = json.loads((HERE/'reference.json').read_text())
    if result!=expected:
        raise ValueError(f'Unexpected census: {result}')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
