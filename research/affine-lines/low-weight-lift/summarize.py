"""Compress a verified rational/nonreal weight sector to transfer statistics."""
import argparse
import hashlib
import itertools
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for name in ('classes','historical','field_reference','transfer_library','pencil','output'):
    parser.add_argument(name,type=Path)
parser.add_argument('weight',type=int,choices=(8,9))
a=parser.parse_args()
sys.path.insert(0,str(a.transfer_library.resolve()))
from structure import canon
colex=sorted(itertools.combinations(range(10),3),key=lambda t:t[::-1])
@lru_cache(maxsize=None)
def shape_data(ties):
    triples=[colex[i] for i in ties]
    degree=Counter(v for t in triples for v in t)
    return canon(triples)[0],[degree[i] for i in range(10)]
bad={line.split()[0] for line in a.historical.read_text().splitlines()}
stats=defaultdict(Counter)
marks=defaultdict(Counter)
groups=defaultdict(Counter)
chambers=Counter()
sym_shapes={}
by_prefix=defaultdict(list)
with tempfile.TemporaryDirectory() as tmp:
    prefix=Path(tmp)
    sym=prefix/'symmetric.jsonl'
    with a.classes.open() as inp, sym.open('w') as rare:
        for line in inp:
            r=json.loads(line)
            key=r['key']
            field='nonreal' if key in bad else 'rational'
            check=stats[field]
            check['classes']+=1
            check['markings']+=r['marks']
            check['chamberOrbits']+=r['orbits']
            signature=' '.join(str(r[f]) for f in ('key','g','marks','F','orbits'))
            bucket = hashlib.sha256(key.encode('ascii')).digest()[0] % 64 if a.weight == 8 else key[:2]
            by_prefix[field,bucket].append(signature.encode('ascii')+b'\n')
            k,degree=shape_data(tuple(i for i,v in enumerate(r['word']) if v=='0'))
            groups[k][0]+=0
            if field=='nonreal':
                continue
            groups[k][r['g']]+=1
            chambers[k]+=r['orbits']
            if r['g']==1:
                assert r['marks']==10
                marks[k].update(degree)
            else:
                print(line.rstrip(),file=rare)
                sym_shapes[key]=k
    target=json.loads(a.field_reference.read_text())
    for field in stats:
        digest=hashlib.sha256()
        for f,p in sorted(by_prefix):
            if f==field:
                for record in sorted(by_prefix[f,p]):
                    digest.update(record)
        stats[field]['sha256']=digest.hexdigest()
    target = target.get("fields", target)
    assert dict(stats)==target and stats['nonreal']['classes']==len(bad)
    sym_degrees=prefix/'degrees.json'
    subprocess.run(['node',Path(__file__).with_name('degrees.cjs'),sym,sym_degrees,a.pencil.resolve()],check=True)
    for key,ds in json.loads(sym_degrees.read_text()).items():
        marks[sym_shapes[key]].update(ds)
shapes={}
for k,orders in sorted(groups.items()):
    mass=sum((Fraction(n,g) for g,n in orders.items() if g),Fraction())
    shapes[f'{k:x}']=dict(mass=str(mass),chambers=chambers[k],mark_degrees=dict(sorted(marks[k].items())))
assert sum(sum(x.values()) for x in marks.values())==target['rational']['markings']
result=dict(weight=a.weight,field_reference=target,shapes=shapes)
a.output.write_bytes((json.dumps(result,indent=2)+'\n').encode())
