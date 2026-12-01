"""Reconcile raw localized mass, projective stabilizers and coordinate coverage."""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from check import check
from partition import partition

def receipt(p,actions_path):
    a=p/'abstract.bin';eligible=p/'eligible.bin'
    components=partition(a,p/'projected.json',eligible)
    bad={bytes.fromhex(r['key']) for r in json.loads((p/'projected.json').read_text())}
    groups=(p/'groups.bin').read_bytes();records=a.read_bytes()
    if len(groups)*26!=len(records):raise ValueError('Group stream length mismatch')
    hist={k:[Counter(),Counter()] for k in ('rational','nonreal')}
    for i,g in enumerate(groups):
        record=records[26*i:26*i+26]
        hist['nonreal' if record[:24] in bad else 'rational'][record[25]][g]+=1
    mass=lambda h:sum(Fraction(n,g) for g,n in h.items())
    parents={}
    for line in actions_path.read_text().splitlines():
        idx,group,_=line.split()
        parents[int(idx)]=int(group)
    raw_masses=[Fraction(0),Fraction(0)]
    raw=[0,0]
    for line in (p/'parent-counts.txt').read_text().splitlines():
        idx,shape,n=map(int,line.split())
        raw[shape]+=n
        raw_masses[shape]+=Fraction(n,parents.get(idx,1))
    for shape in range(2):
        if raw_masses[shape]!=(2+shape)*(mass(hist['rational'][shape])+mass(hist['nonreal'][shape])):
            raise ValueError('Independent raw extension weight mismatch')
    current=eligible;passes=[]
    for name in ('first','second','third'):
        nxt=p/(name+'.pending');coords=p/(name+'.txt')
        counts=check(current,coords,nxt)
        passes.append({'verified':counts,'coordinates_sha256':hashlib.sha256(coords.read_bytes()).hexdigest()})
        current=nxt
    if current.stat().st_size or any(sum(row['verified'][s][c] for row in passes)!=components['eligible'][s][c]
                                     for s in range(2) for c in range(2)):
        raise ValueError('Incomplete witness coverage')
    return dict(raw=raw,abstract_sha256=hashlib.sha256(records).hexdigest(),
                eligible_sha256=hashlib.sha256(eligible.read_bytes()).hexdigest(),groups_sha256=hashlib.sha256(groups).hexdigest(),
                signed_partitions=components,group_orders=hist,mass={k:[str(mass(h)) for h in values] for k,values in hist.items()},
                independent_parent_weight=[str(x) for x in raw_masses],passes=passes)

if __name__=='__main__':
    import sys
    p=Path(sys.argv[1]);r=receipt(p,Path(sys.argv[2]))
    (p/'reference.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r))
