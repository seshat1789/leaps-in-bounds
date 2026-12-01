"""Count affine order types by removing symmetric chamber identifications from F per projective type."""
import argparse
import hashlib
import json
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
for name in ['two', 'four', 'three', 'symmetric', 'exclusions', 'lower', 'out']:
    p.add_argument('--' + name, required=True, type=Path)
a = p.parse_args()
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

projective = [Counter(), Counter()]  # real, nonreal
for row in read(a.two)['rows']:
    shape = tuple(v for v in [row['larger'], row['smaller']] if v)
    for i in range(2):
        projective[i][shape] += row['counts'][i]

three = [row for row in read(a.three) if len(row['triangles']) == 3]
assert len(three) == 5
projective[0][(3,)*3] = sum(sum(row['group_orders'].values()) for row in three)
projective[1][(3,)*3] = read(a.lower)['exclusionAudit']['linear3']['provedDistinct']
assert [side[(3,)*3] for side in projective] == [16324303, 33425]
four = read(a.four)
assert len(four) == 14
for row in four.values():
    assert row['abstract']['classes'] == row['eligible']['classes'] + row['nonreal']['classes']
    for i, sector in enumerate(['eligible', 'nonreal']):
        projective[i][(3,)*4] += row[sector]['classes']

triples = sorted(combinations(range(10), 3), key=lambda t:t[::-1])
def shape_of(word):
    lines = {}
    for t,sign in zip(triples, word, strict=True):
        if sign == '0':
            for pair in combinations(t,2):
                lines.setdefault(pair,set()).update(t)
    return tuple(sorted((len(s) for s in set(map(frozenset,lines.values()))),reverse=True))

loss = [Counter(), Counter()]
bad = set(read(a.exclusions)['symmetric_keys'])
assert len(bad) == 914
seen = set()
for line in a.symmetric.open():
    row = json.loads(line)
    key = row['key']
    assert key not in seen
    seen.add(key)
    shape = shape_of(row['word'])
    if shape not in projective[0]:
        continue
    assert row['F'] == 46 - sum(comb(s-1,2) for s in shape)
    loss[int(key in bad)][shape] += row['F'] - row['orbits']
assert len(seen) == 53999 and bad <= seen
lower = {tuple(r['sizes']):r['lower'] for r in read(a.lower)['buckets']}
rows = []
for shape in sorted(projective[0]):
    F = 46 - sum(comb(s-1,2) for s in shape)
    if shape == (9,):
        # The disconnected projective near-pencil has one orbit of affine charts.
        assert [c[shape] for c in projective] == [1,0] and not any(c[shape] for c in loss)
        loss[0][shape] = F-1
    counts = [F*c[shape] - l[shape] for c,l in zip(projective,loss)]
    assert counts[0] == lower.get(shape,1 if shape==(9,) else None),(shape,counts,lower.get(shape))
    rows.append(dict(sizes=shape, zeros=sum(comb(s,3) for s in shape), F=F,
                     projective=[c[shape] for c in projective], chamberIdentifications=[c[shape] for c in loss],
                     real=counts[0], nonreal=counts[1], abstract=sum(counts)))
def totals(predicate):
    return {k:sum(r[k] for r in rows if predicate(r)) for k in ['real','nonreal','abstract']}
result = dict(rows=rows, atMostTwoRich=totals(lambda r:len(r['sizes'])<=2),
              atMostFourZeros=totals(lambda r:r['zeros']<=4),
              provenance='Two-flat exhaustive census grouped across meeting and disjoint rows. Three-triple counts from the five classified projective group histograms and the independently joined signed exclusions. Four-triple census comprises fourteen shapes with integer witnesses. Signed obstruction membership in complete sectors audited in the supplied lower receipt. Each connected symmetric class contributes F minus its chamber orbit count to identifications. The disconnected near-pencil has one affine chart orbit.',
              inputs={k:{'file':v.name,'sha256':hashlib.sha256(v.read_bytes()).hexdigest()} for k,v in vars(a).items() if k!='out'})
a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print([(r['sizes'],r['real'],r['nonreal']) for r in rows if r['zeros']<=4])
print(result['atMostTwoRich'],result['atMostFourZeros'])
