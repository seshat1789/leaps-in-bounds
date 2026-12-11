"""Verify an explicit signed coordinate permutation onto the authors' archived rows."""
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root/'independent'))
import reconstruct

source = Path(sys.argv[1]) if len(sys.argv)>1 else root/'source/einsteinarena-official.json'
raw = source.read_bytes()
assert sha256(raw).hexdigest() == '0bde9ca2c434d7beb5af63a64a291498e8c264d9a5718b738e92dd70b9ba7761'
original = json.loads(raw)
assert original['n'] == 604 and original['dim'] == 11
target = {tuple(zip(row[::2],row[1::2])) for row in original['vectors']}
rows = [tuple(zip(p,q)) for p,q in reconstruct.pts(reconstruct.select()[0])]
assert len(target) == len(set(rows)) == 604
tail = tuple(j for j in range(11) if any(r[j][1] for r in target))
head = tuple(j for j in range(11) if j not in tail)
assert len(tail) == 3
target_pairs = sorted({tuple(j for j in head if r[j][0]) for r in target
                       if any(r[j][1] for j in tail) and any(r[j][0] for j in head)})
assert len(target_pairs) == 4 and all(len(p)==2 for p in target_pairs)

# Integral backbone supports constrain the permutation before comparing signs.
backbone = [r for r in rows if not any(q for _,q in r)]
target_supports = {tuple(j for j,(u,v) in enumerate(r) if u or v) for r in target if not any(q for _,q in r)}
source_supports = {tuple(j for j,(u,v) in enumerate(r) if u or v) for r in backbone}
matches = []
for pair_perm in permutations(target_pairs):
    for pair_signs in product(range(2),repeat=4):
        trans = [0]*11
        for i,pair in enumerate(reconstruct.pairs):
            for t,old in enumerate(pair):
                trans[old] = pair_perm[i][t^pair_signs[i]]
        for tail_perm in permutations(tail):
            trans[8:] = tail_perm
            if {tuple(sorted(trans[i] for i in s)) for s in source_supports} != target_supports:
                continue
            for signs in product((-1,1),repeat=3):
                scale = (1,)*8 + signs
                def image(row):
                    out = [(0,0)]*11
                    for i,(u,v) in enumerate(row):
                        out[trans[i]] = (scale[i]*u,scale[i]*v)
                    return tuple(out)
                if all(image(r) in target for r in rows[496:]) and all(image(r) in target for r in backbone):
                    matches.append(dict(old_to_new=list(trans),signs=scale))
assert matches
print(json.dumps(dict(matches_with_head_signs_positive=len(matches),example=matches[0]),indent=2))
