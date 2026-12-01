"""Verify the uniform seed certificates and enumerate their three-triple projections."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXPECTED = {
    'disjoint': (837, 580, 5724),
    'mixed': (11211, 4930, 49268),
    'path': (32515, 17142, 171328),
    'star': (7557, 3882, 38721),
    'triangle': (13980, 6891, 68834),
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--proof-code', type=Path, default=HERE.parent/'star-obstructions')
    parser.add_argument('--canonical', type=Path, default=HERE.parent/'long-flat/canonical.cjs')
    args = parser.parse_args()
    sys.path.insert(0, str(args.proof_code.resolve()))
    from verify_obstructions import verify, terms
    expected_hash = 'f930ab72772e853ccb2eb0231382dbcce3b8b7cffe718203fc7784833259ccfb'
    if hashlib.sha256(args.seeds.read_bytes()).hexdigest() != expected_hash:
        raise ValueError('Uniform seed archive SHA-256 mismatch')
    cache = args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    seeds, rules = [], []
    with gzip.open(args.seeds, 'rt', encoding='ascii') as records:
        for rec in map(json.loads, records):
            verify(rec)
            word = rec['word']
            required, strict = set(), []
            for p,a,b,c,d,hi,lo,flag,_ in rec['proof']:
                relation = terms(word,p,a,b,c,d)
                required.update(relation[hi][0])
                required.update(relation[lo][0])
                if flag:
                    strict.append(relation[3-hi-lo][0])
            seeds.append(word)
            rules.append(dict(required=sorted(required), strict=strict))
    if len(seeds) != 242 or len(set(seeds)) != 242:
        raise ValueError('Incomplete seeds')
    seed_path, rules_path = cache/'seeds.txt', cache/'strict.json'
    seed_path.write_bytes(('\n'.join(seeds)+'\n').encode())
    rules_path.write_text(json.dumps(rules))
    completed = subprocess.run(['node', HERE/'seed_projection.cjs', args.canonical.resolve(),
                                seed_path, rules_path, cache], check=True, capture_output=True, text=True)
    observed = {}
    for row in map(json.loads, completed.stdout.splitlines()):
        if row['tested'] != row['direct'] or row['label'] in observed:
            raise ValueError('Non-strict or repeated projection class')
        observed[row['label']] = row['direct'], row['classes'], row['marks']
    if observed != EXPECTED:
        raise ValueError(f'Projection does not match the reference: {observed}')
    print(completed.stdout, end='')

if __name__ == '__main__':
    main()
