"""Reconcile each of the 19 incidence records against the supplied source receipts."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('catalogue', 'geometry', 'four-three', 'double-four', 'four-collinear'):
        parser.add_argument('--' + arg, required=True, type=Path)
    args = parser.parse_args()
    here = Path(__file__).parent
    hashes = json.loads((here / 'source-hashes.json').read_text())
    lf_hashes = json.loads((here / 'source-hashes-lf.json').read_text())

    def read(path, label):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() not in (hashes[label], lf_hashes[label]):
            raise ValueError(f'Unexpected source digest for {label}')
        return json.loads(data)

    catalogue = read(args.catalogue, 'four-triple catalogue')
    geometry = read(args.geometry, 'complete four-triple geometry')
    two = read(args.four_three, 'four-three')
    double = read(args.double_four, 'double-four')
    single = read(args.four_collinear, 'four-collinear')
    assert geometry['classStreamSourceSHA'] == hashes['four-triple catalogue']
    assert geometry['completedBatches'] == 57 and len(catalogue) == 14
    records = json.loads((here / 'certified.json').read_text())
    assert len(records) == len({row['key'] for row in records}) == 19
    for row in records:
        name = row['name']
        if name in catalogue:
            observation = geometry['shapes'][name]
            assert observation['unresolved'] == 0
            counts = catalogue[name]['eligible']
            assert observation['input'] == observation['rational'] == counts['classes']
            assert observation['marks'] == counts['marks']
            assert Fraction(observation['mass']) == Fraction(counts['mass'])
            source = counts['classes'], counts['marks'], counts['mass']
        elif name.startswith('four-three '):
            counts = two[name.split()[-1]]
            source = counts['rationalProjective'], counts['rationalMarked'], counts['rationalMass']
        elif name.startswith('double-four '):
            slot = ['disjoint', 'intersecting'].index(name.split()[-1])
            source = *double['signed_partitions']['eligible'][slot], double['mass']['rational'][slot]
        else:
            assert name == 'sole four'
            order = single['rational']['orders']
            assert row['orders'] == order
            source = sum(order.values()), 1832014, single['rational']['mass']
        actual = row['projective'], row['markings'], Fraction(row['mass'])
        if actual != (source[0], source[1], Fraction(source[2])):
            raise ValueError(f'Inconsistent incidence record for {name}')
    print(f'Checked all {len(records)} incidence records against the pinned source receipts.')


if __name__ == '__main__':
    main()
