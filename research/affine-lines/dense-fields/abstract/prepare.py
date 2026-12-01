from itertools import combinations
from functools import lru_cache
from collections import Counter
import sys,json,hashlib
from pathlib import Path
base=Path(__file__).parent
trips=[(a,b,c) for c in range(9) for b in range(c) for a in range(b)]
pairs=[(a,b) for b in range(9) for a in range(b)]
@lru_cache(maxsize=16384)
def choices(z):
    lines={p:set(p) for p in pairs}
    for t,on in zip(trips,z):
        if on==48:
            for p in combinations(t,2):lines[p].update(t)
    flat=set(map(frozenset,lines.values()))
    weight=sum(len(s)-2 for s in flat)
    if max(map(len,flat))>4 or weight<8:return []
    deg=[sum(i in L for L in flat if len(L)>=3) for i in range(9)]
    valid=[s for s in flat if len(s)<4];out=[]
    def visit(selected,occ,start):
        d=len(selected)
        # Delete a minimum rich-line-degree label in the child. Every child has at least one.
        if weight+d>=12 and all(v+sum(i in s and len(s)==2 for s in selected)>=d for i,v in enumerate(deg)):
            out.append(''.join('0' if any(a in s and b in s for s in selected) else '1' for a,b in pairs))
        if d>=min(deg)+1 or d+(9-len(occ))//2<12-weight:return
        for j in range(start,len(valid)):
            if not occ&valid[j]:visit(selected+[valid[j]],occ|valid[j],j+1)
    visit([],set(),0)
    return out
out=(base/'parents.jsonl').open('w');cnt=Counter()
hashes=['57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd','5a09b12d4634abaf9fe50cbbf530e6d9fb444021dc8beb41a51e201bfa87ba5b']
assert len(sys.argv)==3
for file,expected in zip(sys.argv[1:],hashes):
    data=Path(file).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==expected
    for j,w in enumerate(data.splitlines()):
        if w.count(b'0')<8:continue
        pats=choices(w.translate(bytes.maketrans(b'+-',b'11')))
        if pats:
            out.write(json.dumps([w.decode(),pats])+'\n');cnt[Path(file).name]+=1
print(cnt)

