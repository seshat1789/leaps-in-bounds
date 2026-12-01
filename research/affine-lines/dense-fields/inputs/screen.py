"""Unsigned necessary incidence shapes of dense realizable ten-point configurations."""
from itertools import combinations
from pathlib import Path
from collections import Counter
import sys,json,hashlib
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent.parent/'remarking'))
from structure import canon,OLD,TRIPS
def labelmask(t):return sum(1<<j for j in t)
def flats(edges,n):
    lines={p:labelmask(p) for p in combinations(range(n),2)}
    for t in edges:
        for p in combinations(t,2):lines[p]|=labelmask(t)
    return set(lines.values())
def qualify(edges):
    ls=flats(edges,10)
    return max(s.bit_count() for s in ls)<=4 and sum(s.bit_count()-2 for s in ls)>=12
parents=Path(sys.argv[1]).read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(parents).hexdigest()=='57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd'
patterns={w.translate(bytes.maketrans(b'+-',b'11')) for w in parents.splitlines()}
keys=set();raw=0;eligible=0
for word in sorted(patterns):
    old=[t for t,s in zip(OLD,word) if s==48];lines=flats(old,9)
    if max(s.bit_count() for s in lines)>4:continue
    cost=sum(s.bit_count()-2 for s in lines)
    if cost+4<12:continue
    eligible+=1
    allowed=sorted(L for L in lines if L.bit_count()<4)
    def visit(start,used,selected):
        global raw
        if cost+len(selected)>=12:
            edges=old+[(*p,9) for L in selected for p in combinations([i for i in range(9) if L>>i&1],2)]
            assert qualify(edges)
            keys.add(canon(edges)[0]);raw+=1
        if cost+len(selected)+(9-used.bit_count())//2<12:return
        for j in range(start,len(allowed)):
            L=allowed[j]
            if not used&L:visit(j+1,used|L,selected+[L])
    visit(0,0,[])
known=set()
for line in Path(sys.argv[2]).read_text().splitlines():
    k=int(line.split()[0],16)
    if qualify([t for i,t in enumerate(TRIPS) if k>>i&1]):known.add(k)
assert known<=keys
for filename,values in [('shape-hex.txt',keys),('without-known-witness.txt',keys-known)]:
    (base/filename).write_bytes(''.join(f'{k:030x}\n' for k in sorted(values)).encode())
print(dict(patterns=len(patterns),eligible=eligible,raw=raw,shapes=len(keys),witnessed=len(known),unwitnessed=len(keys-known)))

