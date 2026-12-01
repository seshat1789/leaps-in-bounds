"""Reconcile the census of ten projective points with at most two multiple lines."""
import argparse
import base64
from collections import defaultdict
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path

T=sorted(itertools.combinations(range(10),3),key=lambda t:t[::-1])
ZEROS=tuple(tuple(i for i in range(5) if b//3**(4-i)%3==1) for b in range(243))

@lru_cache(maxsize=16384)
def shape(zeros):
    pair={}
    for k in zeros:
        a,b,c=T[k];bits=(1<<a)|(1<<b)|(1<<c)
        for i,j in ((a,b),(a,c),(b,c)):
            pair[i,j]=pair.get((i,j),0)|bits
    flats=sorted(set(pair.values()),key=lambda x:-x.bit_count())
    if len(flats)>2:return None
    sizes=[v.bit_count() for v in flats]
    return tuple(sizes+[0]*(2-len(sizes))+[int(len(flats)==2 and bool(flats[0]&flats[1]))])

def compute(classes_path,four_three,double_four):
    # Columns: rational projective, nonrealizable projective, rational marks, nonrealizable marks.
    # Uniform projective totals are in FMM Tables 1 and 2. The marked counts
    # are the unrestricted pseudoline and certified real general-position censuses.
    totals={
        (0,0,0):[312114,242,3111341,2319],
        (3,0,0):[2437321,2452,24367151,24427],
        (3,3,0):[2717254,3379,27158685,33713],
        (3,3,1):[5612231,8321,56108530,83154],
        (4,0,0):[183709,99,1832014,973],
    }
    for name in ('disjoint','intersecting'):
        rec=four_three[name]
        totals[4,3,int(name=='intersecting')]=[rec['rationalProjective'],rec['forbiddenProjective'],rec['rationalMarked'],rec['forbiddenMarked']]
    data=double_four['signed_partitions']
    for j in (0,1):
        r,m=data['eligible'][j];f,n=data['nonreal'][j]
        totals[4,4,j]=[r,f,m,n]
    if hashlib.sha256(classes_path.read_bytes()).hexdigest()!='97fc531774a4c963daa99420c258d48c9ddd3da69b3e620f79bdf591947b3a8f':
        raise ValueError('Long-flat class stream SHA-256 mismatch')
    long=defaultdict(lambda:[0,0,0,0]);selected=0
    for line in classes_path.read_text('ascii').splitlines():
        key,largest,marks,field=line.split()
        if key=='near-pencil':
            if (largest,marks,field)!=('9','2','rational'):raise ValueError('Bad near-pencil record')
            s=(9,0,0)
        else:
            raw=base64.b64decode(key,validate=True)
            s=shape(tuple(5*j+i for j,b in enumerate(raw) for i in ZEROS[b]))
        if s is None:continue
        if s[0]!=int(largest) or s[0]<5 or field not in ('rational','nonreal'):
            raise ValueError('Invalid multiple-line classification')
        col=int(field=='nonreal');long[s][col]+=1;long[s][col+2]+=int(marks);selected+=1
    if totals.keys()&long.keys():raise ValueError('Overlapping incidence cells')
    totals.update(long)
    return dict(columns=['rational_projective','nonreal_projective','rational_markings','nonreal_markings'],
        rows=[dict(larger=a,smaller=b,shared=bool(c),counts=v) for (a,b,c),v in sorted(totals.items())],
        long_projective_selected=selected,
        total=[sum(row[k] for row in totals.values()) for k in range(4)])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('classes','four_three','double_four','output'):p.add_argument(arg,type=Path)
    a=p.parse_args()
    result=compute(a.classes,json.loads(a.four_three.read_text()),json.loads(a.double_four.read_text()))
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(result['total'],len(result['rows']),result['long_projective_selected'])
