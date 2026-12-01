"""List all labeled four-edge incidence patterns with the first edge fixed."""
from itertools import combinations,permutations
from collections import Counter
import json
from pathlib import Path
import sys;src=Path(__file__).parent;w=Path(sys.argv[1])
tr=list(combinations(range(10),3))
def pattern(edges):
    masks=[0]*10
    for j,t in enumerate(edges):
        for v in t:masks[v]|=1<<j
    return sum(1<<(4*m) for m in masks)
rows=json.loads((src/'shapes.json').read_text())
rows.append(dict(id='four-collinear',lines=list(combinations(range(4),3))))
keys={}
for i,row in enumerate(rows):
    for order in permutations(row['lines']):
        k=pattern(order)
        if k in keys and keys[k]!=i:raise ValueError('duplicate classes')
        keys[k]=i
counts=Counter()
for edges in combinations(tr[1:],3):
    fam=[tr[0],*edges]
    if any(len(set(t)&set(u))>1 for t,u in combinations(fam,2)):
        if len(set().union(*map(set,fam)))!=4:continue
    counts[keys[pattern(fam)]]+=1
assert set(counts)==set(range(len(rows))) and len(rows)==15
(w/'lookup.txt').write_text(''.join(f'{k:x} {v}\n' for k,v in sorted(keys.items())))
(w/'shape-ids.json').write_text(json.dumps([r['id'] for r in rows]))
print([(rows[i]['id'],counts[i]*30) for i in sorted(counts)]) # C(10,3)/4=30

