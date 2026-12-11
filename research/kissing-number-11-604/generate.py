"""Reconstruct the sign orbits of the 604-point Appendix B configuration."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import argparse
import json
import sys

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', nargs='?', type=Path, default=root/'native/LeapsInBounds/Proofs/K11')
parser.add_argument('--compare', type=Path, help='Also compare with the hash-pinned Baker JSON file')
parser.add_argument('--receipt', type=Path)
args = parser.parse_args()
sys.path.insert(0,str(root/'independent'))
import reconstruct

def canonical(row):
    head, mask = [], 0
    for i,(u,v) in enumerate(row[:8]):
        assert v == 0
        head.append((abs(u),0))
        if u < 0:
            mask |= 1 << i
    tail = row[8:]
    first = next((x for pair in tail for x in pair if x),0)
    if first < 0:
        mask |= 256
        tail = tuple((-a,-b) for a,b in tail)
    return tuple(head) + tuple(tail), mask

def sign(seed,mask):
    return tuple((-x,-y) if mask & (1 << min(8,i)) else (x,y) for i,(x,y) in enumerate(seed))

def gram(row,other):
    return (sum(a*c+2*b*d for (a,b),(c,d) in zip(row,other)),
            sum(a*d+b*c for (a,b),(c,d) in zip(row,other)))

def at_most_18(row,other):
    a,b = gram(row,other)
    return reconstruct.sign(a-18,b) <= 0

reconstructed = {tuple(zip(p,q)) for p,q in reconstruct.pts(reconstruct.select()[0])}
assert len(reconstructed) == 604

# Test equality after an explicit permutation on the eight head coordinates.
# Tail coordinates, including the frame, stay in the published basis.
matches = []
if args.compare:
    raw = args.compare.read_bytes()
    assert sha256(raw).hexdigest() == '25b0cd72351462ee3f74d10621212735d91d94161b8757c405b83e406786b6e6'
    published = {tuple(tuple(v) for v in row) for row in json.loads(raw)['scaledPointsZSqrt2']}
    assert len(published) == 604
    for permutation in permutations(range(4)):
        for swaps in product(range(2),repeat=4):
            trans = [0]*8
            for i,pair in enumerate(reconstruct.pairs):
                for t,old in enumerate(pair):
                    trans[old] = reconstruct.pairs[permutation[i]][t^swaps[i]]
            def image(row):
                moved = list(row)
                for old,new in enumerate(trans):
                    moved[new] = row[old]
                return tuple(moved)
            if all(image(row) in published for row in reconstructed):
                matches.append(list(trans))
    assert matches

groups = defaultdict(set)
for row in reconstructed:
    seed,mask = canonical(row)
    assert sign(seed,mask) == row
    groups[seed].add(mask)
seeds = sorted(groups)
assert {sign(seed,m) for seed in groups for m in groups[seed]} == reconstructed
for seed,masks in groups.items():
    assert all(gram(sign(seed,m),sign(seed,m)) == (36,0) for m in masks)
    assert all(at_most_18(sign(seed,i),sign(seed,j)) for i,j in combinations(masks,2))
for seed,other in combinations(seeds,2):
    assert at_most_18(seed,other) and at_most_18(seed,sign(other,256))
within = sum(len(ms)*(len(ms)-1)//2 for ms in groups.values())
cross = len(seeds)*(len(seeds)-1)
receipt = dict(shapes=len(seeds),total=sum(map(len,groups.values())),
    group_size_counts=dict(sorted(Counter(map(len,groups.values())).items())),
    within_group_tests=within,cross_group_envelope_tests=cross)
if args.compare:
    receipt.update(exact_relabelings=len(matches),permutation_on_first_eight=matches[0])
if args.receipt:
    args.receipt.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(receipt)

dest = args.output
dest.mkdir(parents=True,exist_ok=True)
lines = ['module','', 'public import LeapsInBounds.Proofs.K11.Groups',
         'import Mathlib.Data.Fin.VecNotation','', '@[expose] public section','',
         'namespace Kissing11Field','',
         '/- The two integer coefficients in a coordinate give its numerator in ℤ[√2].',
         'Each nine-bit mask flips selected head coordinates and optionally the entire tail. -/', '']
for i,seed in enumerate(seeds):
    pts = ', '.join(f'({a},{b})' for a,b in seed)
    masks = ','.join(map(str,sorted(groups[seed])))
    lines.append(f'def group{i} : SignGroup := ⟨![{pts}], [{masks}]⟩')
count = len(seeds)
lines += ['',f'def tail{count} : List SignGroup := []']
for i in reversed(range(count)):
    lines.append(f'def tail{i} : List SignGroup := group{i} :: tail{i+1}')
lines += ['', 'def witnessGroups : List SignGroup := tail0','',
          'set_option maxHeartbeats 0','set_option maxRecDepth 20000','',
          f'private theorem good{count} : groupsGood tail{count} = true := by decide +kernel']
for i in reversed(range(count)):
    lines += [f'private theorem step{i} : groupStep group{i} tail{i+1} = true := by decide +kernel',
              f'private theorem good{i} : groupsGood tail{i} = true :=',
              f'  groupsGood_cons group{i} tail{i+1} step{i} good{i+1}']
lines.extend(['', 'theorem certificateGood : groupsGood witnessGroups = true := good0',
              'theorem certificateCount : (witnessGroups.flatMap members).length = 604 := by decide +kernel',
              '', 'end Kissing11Field',''])
(dest/'Data.lean').write_bytes('\n'.join(lines).encode('utf-8'))
