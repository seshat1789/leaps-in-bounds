"""Verify every integer matrix against the signed weight-nine catalogue."""
import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIPLES = sorted(itertools.combinations(range(10), 3), key=lambda t: t[::-1])


def signed_word(columns):
    signs = []
    for a, b, c in TRIPLES:
        x, y, z = columns[a]
        u, v, w = columns[b]
        p, q, r = columns[c]
        d = x*(v*r-w*q) - y*(u*r-w*p) + z*(u*q-v*p)
        signs.append('+' if d > 0 else '-' if d < 0 else '0')
    return ''.join(signs)


def weight(word):
    flats = {}
    for triple, sign in zip(TRIPLES, word):
        if sign == '0':
            for pair in itertools.combinations(triple, 2):
                flats.setdefault(pair, set()).update(triple)
    return sum(len(f)-2 for f in {frozenset(v) for v in flats.values()})


def audit(abstract):
    catalogue = {}
    with (abstract/'classes.jsonl').open(encoding='ascii') as records:
        for line in records:
            r = json.loads(line)
            if r['key'] in catalogue or len(r['word']) != 120 or weight(r['word']) != 9:
                raise ValueError('Malformed or repeated class ' + r['key'])
            catalogue[r['key']] = r
    fields = {}
    with (abstract/'historic-keys.txt').open(encoding='ascii') as keys:
        for line in keys:
            key = line.strip()
            if key in fields or key not in catalogue:
                raise ValueError('Invalid historical exclusion ' + key)
            fields[key] = 'nonreal'
    with gzip.open(HERE/'coordinates.txt.gz', 'rt', encoding='ascii') as matrices:
        eligible = sorted(catalogue.keys() - fields.keys())
        for key, line in itertools.zip_longest(eligible, matrices):
            if key is None or line is None:
                raise ValueError('Matrix row count differs from the eligible signed list')
            tokens = line.split()
            nums = list(map(int, tokens))
            if key in fields or len(nums) != 30:
                raise ValueError('Malformed or repeated matrix ' + key)
            if signed_word([nums[i:i+3] for i in range(0,30,3)]) != catalogue[key]['word']:
                raise ValueError('Signed determinant mismatch ' + key)
            fields[key] = 'rational'
    summary = {}
    for key in sorted(catalogue):
        r = catalogue[key]
        bucket = fields.get(key, 'unresolved')
        values = summary.setdefault(bucket,[0,0,0,hashlib.sha256()])
        values[0] += 1
        values[1] += r['marks']
        values[2] += r['orbits']
        values[3].update((' '.join(str(r[k]) for k in ('key','g','marks','F','orbits'))+'\n').encode('ascii'))
    return {f:dict(classes=n,markings=m,chamberOrbits=c,sha256=h.hexdigest()) for f,(n,m,c,h) in summary.items()}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--abstract',required=True,type=Path,help='Replayed weight-nine signed abstract catalogue directory')
    ap.add_argument('--output', type=Path, help='Write a classified signed JSONL table after verification')
    args = ap.parse_args()
    result = audit(args.abstract)
    if result != json.loads((HERE/'reference.json').read_text(encoding='ascii')):
        raise ValueError('Field or orbit summary disagrees with reference')
    if args.output:
        source = args.abstract/'classes.jsonl'
        exclusions = args.abstract/'historic-keys.txt'
        if args.output.resolve() in (source.resolve(), exclusions.resolve()):
            raise ValueError('Output path must differ from the input catalogue and exclusions')
        bad = set(exclusions.read_text(encoding='ascii').splitlines())
        with source.open(encoding='ascii') as records, args.output.open('w', encoding='ascii', newline='\n') as out:
            for line in records:
                r = json.loads(line)
                r['field'] = 'nonreal' if r['key'] in bad else 'rational'
                out.write(json.dumps(r,separators=(',',':'))+'\n')
    print(json.dumps(result, indent=2))
