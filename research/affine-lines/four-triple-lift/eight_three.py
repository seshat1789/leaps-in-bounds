"""Classify all linear (8_3) point-line incidence systems."""
from itertools import combinations,permutations,product
from collections import Counter
edges=[t for t in combinations(range(8),3) if len({v//2 for v in t})==3]
pairs={q for q in combinations(range(8),2) if q[0]//2!=q[1]//2}
opts={q:[t for t in edges if set(q)<=set(t)] for q in pairs}
systems=[]
def visit(todo,blocks):
    if not todo:
        systems.append(tuple(sorted(blocks)));return
    q=min(todo)
    for t in opts[q]:
        used=set(combinations(t,2))
        if used<=todo:visit(todo-used,blocks+[t])
visit(pairs,[])
rep=min(systems);orbit=set()
for perm in permutations(range(4)):
    for swaps in product(range(2),repeat=4):
        trans=[2*perm[i//2]+(i%2^swaps[i//2]) for i in range(8)]
        orbit.add(tuple(sorted(tuple(sorted(trans[j] for j in t)) for t in rep)))
assert orbit==set(systems)
print(len(systems),rep)
