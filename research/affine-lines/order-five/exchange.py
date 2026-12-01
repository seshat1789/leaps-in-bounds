"""Verify the strong signed basis-exchange axiom individually for all 27 witnesses."""
from pathlib import Path
from itertools import permutations
from collections import Counter
import json
from fractions import Fraction
w=Path(__file__).parent
tr=[(a,b,c) for c in range(10) for b in range(c) for a in range(b)]
out=[]
for r in map(json.loads,(w/'groups.jsonl').read_text().splitlines()):
    s={}
    for t,ch in zip(tr,r['word']):
        z='-0+'.index(ch)-1
        for perm in permutations(t):s[perm]=z*(-1)**sum(a>b for i,a in enumerate(perm) for b in perm[i+1:])
    for t in tr:
        rot=tuple(5*(v//5)+(v+1)%5 for v in t)
        assert s[t]==s[rot]
    bases=[t for t in tr if s[t]]
    checks=0
    for x in bases:
        for i in range(3):
            a,b,c=x[i:]+x[:i]
            for y in bases:
                demand=s[a,b,c]*s[y]
                for j,u in enumerate(y):
                    yp=y[:j]+(a,)+y[j+1:]
                    if s.get((u,b,c),0)*s.get(yp,0)==demand:break
                else:raise ValueError((x,i,y))
                checks+=1
    out.append(dict(key=r['key'],exchanges=checks))
result=dict(classes=len(out),pairs=sum(r['exchanges'] for r in out),by_class=out)
(w/'exchange-reference.json').write_text(json.dumps(result,indent=2));print(result['classes'],result['pairs'])
