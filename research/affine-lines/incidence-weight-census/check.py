import hashlib,json,sys
from fractions import Fraction
from pathlib import Path
base=Path(sys.argv[2])
cache=Path(sys.argv[1])
rows=list(map(json.loads,(base/'classes.jsonl').read_text().splitlines()))
mass=sum(Fraction(1,r['g']) for r in rows)
assert len({r['key'] for r in rows})==len(rows)
data=''.join(f"{r['key']} {r['g']} {r['marks']} {r['F']} {r['orbits']}\n" for r in sorted(rows,key=lambda r:r['key'])).encode()
report=dict(classes=len(rows),markings=sum(r['marks'] for r in rows),chamberOrbits=sum(r['orbits'] for r in rows),mass=str(mass),sha256=hashlib.sha256(data).hexdigest())
independent=0
for side in ('positive','negative'):
    orders={}
    for line in (cache/f'{side}-actions.txt').read_text().splitlines():
        idx,g,e=line.split();orders[int(idx)]=len(e.split(','))
    counts=dict(tuple(map(int,s.split())) for s in (base/f'{side}-counts.txt').read_text().splitlines())
    part=sum(Fraction(n,orders.get(i,1)) for i,n in counts.items())
    report[side]=dict(parents=len(counts),extensions=sum(counts.values()),mass=str(part));independent+=part
assert independent==10*mass,(independent,mass)
report['allDeletionMass']=str(independent)
(base/'reference.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
