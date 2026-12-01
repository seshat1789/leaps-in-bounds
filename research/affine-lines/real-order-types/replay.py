"""Reproduce the two bounds for realizable order types on ten distinct planar points."""
import argparse
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('nonreal-words', 'order-cache', 'lift-cache', 'cache'):
        parser.add_argument('--' + name, required=True, type=Path)
    parser.add_argument('--siblings', type=Path, default=HERE.parent)
    args = parser.parse_args()
    cache = args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    words = args.nonreal_words.resolve()
    table = args.lift_cache / 'updated-masses.tsv'
    symmetric = args.order_cache / 'symmetric.jsonl'
    controls = args.order_cache / 'audit.txt'
    ref = json.loads((HERE / 'reference.json').read_text())
    for path, key in [(words,'nonreal_words'),(table,'mass_table'),(symmetric,'symmetric')]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != ref['sha256'][key]:
            raise ValueError(f'Unexpected input stream {path}')
    seeds = args.siblings / 'one-triple/seed-proofs.jsonl.gz'
    with gzip.open(seeds, 'rt') as source:
        seed_data = ''.join(json.loads(row)['word'] + '\n' for row in source).encode()
    if hashlib.sha256(seed_data).hexdigest() != ref['sha256']['uniform_words']:
        raise ValueError('Uniform sign stream differs from the certified seeds')
    seed_file = cache / 'seeds.txt'
    seed_file.write_bytes(seed_data)
    excluded = cache / 'exclusions.json'
    lower = cache / 'lower.json'
    def run(*cmd):
        subprocess.run(list(map(str,cmd)),check=True)
    run('node', HERE/'obstructed.cjs', args.siblings/'ten-point-order-types/pencil.cjs',
        seed_file, words, 'text', excluded)
    run(sys.executable, HERE/'lower.py', table, lower, '--four', '--symmetric', symmetric,
        '--exclusions', excluded, '--nonreal-words', words)
    independent = cache / 'independent.json'
    run(sys.executable, HERE/'independent.py', '--exclusions', excluded, '--masses', table,
        '--symmetric', symmetric, '--controls', controls, '--nonreal-words', words,
        '--seeds', seeds, '--abstract', args.order_cache/'result.json', '--out', independent)
    audit = json.loads(independent.read_text())
    low = json.loads(lower.read_text())
    upper = json.loads(excluded.read_text())
    if not (audit['lower'] == low['realOrderTypesAtLeast'] == ref['lower'] and
            audit['upper'] == upper['upper'] == ref['upper'] and
            audit == ref['independent'] and low['exclusionAudit'] == ref['complete_sector_exclusions']):
        raise ValueError('The two independent bounds calculations must reproduce the published receipt')
    profiles = cache / 'profiles.json'
    run(sys.executable,HERE/'profile_counts.py','--two',args.siblings/'two-multiple-lines/reference.json',
        '--four',args.siblings/'four-triple-census/complete.json','--three',args.siblings/'stratified-lift/shape-inputs.json',
        '--symmetric',symmetric,'--exclusions',excluded,'--lower',lower,'--out',profiles)
    profile_result=json.loads(profiles.read_text())
    profile_ref=json.loads((HERE/'profile-reference.json').read_text())
    if any(profile_result[key] != profile_ref[key] for key in ('rows','atMostTwoRich','atMostFourZeros')):
        raise ValueError('Exact realizability strata differ from the checked totals')
    print(f"Realizable planar order types on ten points: {audit['lower']:,} to {audit['upper']:,}.")

if __name__ == '__main__':
    main()
