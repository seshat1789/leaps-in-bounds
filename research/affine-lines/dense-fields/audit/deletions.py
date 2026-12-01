"""Compare nine-point deletions by exact incidence isomorphism."""
import json,itertools,sys
from pathlib import Path
w=Path(__file__).parent
tr=sorted(itertools.combinations(range(10),3),key=lambda a:a[::-1])
tr9=sorted(itertools.combinations(range(9),3),key=lambda a:a[::-1])
sig='0000++++++++++++0++++++++++0--+----++++++++0-+0---+++0+++++++++++0++0--0+++++-++++++'
target={x for x,v in zip(tr9,sig) if v=='0'}
def degree(z,i):return sum(i in t for t in z)
def matches(z,pts):
    if len(z)!=len(target):return False
    groups={}
    for i in pts:groups.setdefault(degree(z,i),[]).append(i)
    order=sum(groups.values(),[])
    pools=[[i for i in range(9) if degree(target,i)==d] for d in groups]
    if any(len(g)!=len(v) for g,v in zip(pools,groups.values())):return False
    for image in itertools.product(*(itertools.permutations(p) for p in pools)):
        m=dict(zip(order,itertools.chain.from_iterable(image)))
        if {tuple(sorted(m[i] for i in t)) for t in z}==target:return True
    return False
def main():
    rows=list(map(json.loads,Path(sys.argv[1]).read_text().splitlines()));total=[0,0]
    for r in rows:
        z={t for t,s in zip(tr,r['word']) if s=='0'}
        found=[i for i in range(10) if matches({t for t in z if i not in t},[j for j in range(10) if i!=j])]
        assert found==r['perlesDeletions']
        total[bool(found)]+=1
    print('Non-Perles and Perles classes:',total)
    (w/'controls.txt').write_bytes(''.join(f"{r['word']} {r['g']} {r['F']} {r['orbits']}\n" for r in rows).encode())
if __name__=='__main__':main()
