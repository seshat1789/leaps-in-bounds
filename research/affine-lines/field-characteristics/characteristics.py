"""Join positive-characteristic certificates to original ten-element catalogue indices."""
import argparse
from collections import Counter
import csv
import json
import lzma
from pathlib import Path
import sys
from itertools import combinations
from math import comb

def read(path):
    return json.loads(path.read_bytes())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('catalogue','unsigned','rational','algebraic','finite','small','out'):
        parser.add_argument('--'+arg,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(a.unsigned.resolve()))
    from field_audit import load_catalogue
    from catalogue import decode_shape
    from geometry import triples
    geometries,index=load_catalogue(a.catalogue,10)
    with (a.unsigned/'catalogue.tsv').open(encoding='ascii') as f:
        status={int(r['catalogue_index']):r['characteristic_zero_status'] for r in csv.DictReader(f,delimiter='\t')}
    sets={}
    rational=read(a.rational/'reference.json')['exceptionRows']
    for i,s in status.items():
        if s=='rational':
            sets[i]=('all_except',tuple(rational.get(str(i),[])))
    for shape,excluded in read(a.algebraic/'excluded-primes.json').items():
        i=index.find(decode_shape(shape))
        assert i not in sets and status[i] in ('real-quadratic','real-cubic','complex-nonreal')
        sets[i]=('all_except',tuple(sorted(excluded)))
    for r in json.loads(lzma.decompress((a.finite/'proofs.json.xz').read_bytes())):
        i=r['index']
        assert i not in sets and status[i] in ('orientable-noncomplex','unorientable-noncomplex')
        sets[i]=('only',tuple(r['allowed']) if 'rejection' not in r else ())
    assert set(sets)==set(status)==set(geometries)
    assert all(set(ps)<={2,3,5} and len(set(ps))==len(ps) for _,ps in sets.values())
    def permits(i,p):
        kind,primes=sets[i]
        return (kind=='only')==(p in primes)
    names={q:{i for i in sets if permits(i,q)} for q in (2,3,5,7)}
    original=lzma.decompress(a.catalogue.read_bytes()).decode('ascii').splitlines()
    small=read(a.small/'reference.json')+[json.loads(lzma.decompress((a.small/'reference-seven.json.xz').read_bytes()))]
    small_result={}
    for ref in small:
        q=ref['order']
        p=2 if q==4 else q
        if q==4:
            def prod(x,y):
                z=(x if y&1 else 0)^((x<<1) if y&2 else 0)
                return z^7 if z&4 else z
        def det(a,b,c):
            pos=[(a[i],b[(i+1)%3],c[(i+2)%3]) for i in range(3)]
            neg=[(a[i],b[(i+2)%3],c[(i+1)%3]) for i in range(3)]
            if q==4:
                v=0
                for x,y,z in pos+neg:
                    v^=prod(prod(x,y),z)
                return v
            return (sum(x*y*z for x,y,z in pos)-sum(x*y*z for x,y,z in neg))%q
        ids=set()
        for r in ref['records']:
            i=r['index']
            assert i in names[p] and i not in ids
            pts=r['points']
            assert len(pts)==10 and all(len(v)==3 and all(0<=x<q for x in v) for v in pts)
            word=''.join('*' if det(pts[j],pts[k],pts[l]) else '0' for j,k,l in triples(10))
            assert word==original[i],(q,i)
            ids.add(i)
        assert len(ids)==ref['matroids']
        assert sum(r['subsets'] for r in ref['records'])==comb(q*q+q+1,10)
        small_result[q]={'matroids':len(ids),'pgl_orbits':sum(r['pgl_orbits'] for r in ref['records']),
                         'determinants':120*len(ids),'by_char_zero':dict(Counter(status[i] for i in sorted(ids)))}
    hist=Counter(sets.values())
    report={'patterns':[{'kind':k,'primes':ps,'count':n} for (k,ps),n in sorted(hist.items())],
            'algebraic_closure_counts':{p:len(s) for p,s in names.items()},'finite_fields':small_result}
    with (a.out/'characteristics.tsv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(['catalogue_index','kind','primes'])
        for i,(kind,ps) in sorted(sets.items()):
            writer.writerow([i,kind,','.join(map(str,ps))])
    (a.out/'reference.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report)
if __name__=='__main__':
    main()
