"""Independently recover every reciprocal-group mass through each deletion incidence profile."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations,combinations
from fractions import Fraction
import json,re,hashlib,sys
SRC=Path(__file__).parent.resolve();D=Path(sys.argv[1]).resolve()
cache=Path(sys.argv[2]).resolve()
tr=[(a,b,c) for c in range(9) for b in range(c) for a in range(b)]
def signature(edges):
    m=[0]*10
    for j,e in enumerate(edges):
        for v in e:m[v]|=1<<j
    return tuple(sorted(x for x in m if x))
shapes=json.loads((SRC/'shapes.json').read_text())
shapes.append(dict(id='four-collinear',lines=list(combinations(range(4),3))))
keys={};possible={}
for j,r in enumerate(shapes):
    profile=Counter()
    for v in range(10):
        edges=[e for e in r['lines'] if v not in e]
        signs=[signature(q) for q in permutations(edges)]
        name=min(signs)
        for q in signs:keys[q]=name
        profile[name]+=1
    possible[j]=profile
def audit(partial=False):
    mass=defaultdict(Counter);marked=Counter();total=Counter();files={}
    for label,paths in [('positive',sorted((D/'chunks').glob('*.txt'))),('negative',[D/'negative.txt'])]:
        if not partial and label=='positive':assert len(paths)==57
        lookup=(cache/(label+'-parents.txt')).read_bytes().splitlines();i=-1;observed=0;h=hashlib.sha256()
        for path in paths:
            for line in path.read_bytes().splitlines():
                h.update(line+b'\n')
                index,order,*counts=map(int,line.split());assert i<index and len(counts)==30;i=index
                word=lookup[i];hits=[tr[m.start()] for m in re.finditer(b'0',word)]
                signature_old=keys[signature(hits)]
                for j,(raw,n) in enumerate(zip(counts[:15],counts[15:])):
                    if raw or n:
                        assert raw>=n>0 and signature_old in possible[j]
                        mass[j,signature_old][order]+=raw
                        marked[j,signature_old]+=n;total[j]+=n
                observed+=1
        if not partial or label=='negative':assert observed==sum(w.count(b'0')<=4 for w in lookup)
        files[label]={'rows':observed,'sha256_lf':h.hexdigest()}
    results={}
    for j,r in enumerate(shapes):
        vals=[];anchors=[];labels=[]
        for d,k in possible[j].items():
            value=sum(Fraction(raw,order) for order,raw in mass[j,d].items())/k
            marks=marked[j,d];vals.append(value)
            if k==1:anchors.append(marks)
            labels.append(dict(deletion=list(d),multiplicity=k,marked=marks,mass=str(value)))
        if not partial:assert len(set(vals))==1 and len(set(anchors))<=1
        results[r['id']]=dict(marked=total[j],mass=str(vals[0]),projective=(anchors[0] if anchors else None),independent_deletions=labels)
    payload=dict(complete=not partial,marked=sum(total.values()),details=results,parents=files)
    if not partial:
        assert results['four-collinear']['marked']==1832987
        assert Fraction(results['four-collinear']['mass'])==Fraction(366255,2)
        (D/'reference.json').write_text(json.dumps(payload,indent=2))
    expected=json.loads((SRC/'reference.json').read_text())
    if payload!=expected:raise ValueError('independent shape distribution changed')
    print(files);print('Marked',sum(total.values()))
    for key,r in results.items():print(key,r['marked'],r['mass'],r['projective'])
if __name__=='__main__':audit('--partial' in sys.argv)

