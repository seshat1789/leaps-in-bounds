import argparse,hashlib,json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import sys,time
p=argparse.ArgumentParser()
p.add_argument('out',type=Path);p.add_argument('cache',type=Path);p.add_argument('remarking',type=Path)
p.add_argument('--follow',action='store_true')
a=p.parse_args()
sys.path.insert(0,str(a.remarking.resolve()))
from structure import canon
T=[(a,b,c) for c in range(10) for b in range(c) for a in range(b)]
@lru_cache(maxsize=60000)
def shape(z):
    return '%030x'%canon([t for t,s in zip(T,z) if s=='0'])[0]
old={k:int(m) for k,m in map(str.split,(a.out/'historic-keys.txt').open())}
n=marks=orbits=hm=ho=hits=0
orders=Counter();shapes=Counter();stream=hashlib.sha256()
def records(src):
    carry=b''
    while True:
        line=src.readline()
        if line:
            carry+=line
            if carry.endswith(b'\n'):
                yield carry
                carry=b''
                continue
        if not line and (not a.follow or (a.out/'finished').exists()):
            assert not carry
            return
        time.sleep(.2)
with (a.out/'classes.jsonl').open('rb') as src:
    for line in records(src):
        stream.update(line);r=json.loads(line)
        g,m,o=r['g'],r['marks'],r['orbits'];orders[g]+=1;n+=1;marks+=m;orbits+=o
        shapes[shape(r['word'].replace('+','1').replace('-','1'))]+=1
        if r['key'] in old:
            assert old.pop(r['key'])==m
            hits+=1;hm+=m;ho+=o
assert not old
mass=sum(Fraction(v,g) for g,v in orders.items());deletion={}
for side in ('positive','negative'):
    orders9={int(i):len(e.split(',')) for i,g,e in map(str.split,(a.cache/(side+'-actions.txt')).open())}
    groups=Counter();raw=parents=0
    for i,c in map(str.split,(a.out/(side+'-counts.txt')).open()):
        c=int(c);groups[orders9.get(int(i),1)]+=c;raw+=c;parents+=1
    deletion[side]=dict(parents=parents,suffixes=raw,mass=str(sum(Fraction(v,g) for g,v in groups.items())))
assert mass*10==sum(Fraction(d['mass']) for d in deletion.values())
res=dict(classes=n,marks=marks,chamberOrbits=orbits,groupOrders=orders,mass=str(mass),deletions=deletion,historic=dict(classes=hits,marks=hm,chamberOrbits=ho),shapes=len(shapes),catalogueSHA256=stream.hexdigest())
(a.out/'shape-counts.json').write_text(json.dumps(shapes,sort_keys=True)+'\n')
(a.out/'reference.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
