"""Verify incidence-only certificates for ten labelled simple projective points."""
import argparse
import itertools
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE=Path(__file__).resolve().parent
LABELS=set(range(10))
TRIPLES=tuple(itertools.combinations(range(10),3))
ORIGIN=(0,0,0,0)
ONE={ORIGIN:1}
ZERO={}


def add(p,q,sign=1):
    r=p.copy()
    for k,v in q.items():
        val=r.get(k,0)+sign*v
        if val:r[k]=val
        else:r.pop(k,None)
    return r


def mul(p,q):
    out={}
    for a,u in p.items():
        for b,v in q.items():
            k=tuple(i+j for i,j in zip(a,b))
            out[k]=out.get(k,0)+u*v
    return {k:v for k,v in out.items() if v}


def cross(p,q):
    return [add(mul(p[i],q[j]),mul(p[j],q[i]),-1) for i,j in ((1,2),(2,0),(0,1))]


def bracket(p,q,r):
    n=cross(p,q)
    return add(add(mul(n[0],r[0]),mul(n[1],r[1])),mul(n[2],r[2]))


def divides(f,g):
    if not f or not g:return False
    top=max(f)
    while g:
        mon=max(g);delta=tuple(a-b for a,b in zip(mon,top))
        if min(delta)<0:return False
        term={delta:Fraction(g[mon],f[top])}
        g=add(g,mul(f,term),-1)
    return True


def test(condition,message):
    if not condition:raise ValueError(message)


def verify(row):
    mask=int(row['shape'],16)
    test(0<=mask<1<<len(TRIPLES),'Invalid incidence mask')
    flat={t for i,t in enumerate(TRIPLES) if mask>>i&1}
    def zero(indices):return tuple(sorted(indices)) in flat
    if 'points' in row:
        pts=row['points']
        test(len(pts)==10 and all(len(p)==3 and all(isinstance(v,int) for v in p) for p in pts),'Invalid integer coordinates')
        pts=[[{ORIGIN:x} if x else {} for x in p] for p in pts]
        for t in TRIPLES:
            test((not bracket(*(pts[i] for i in t)))==zero(t),'Direct integer witness mismatch')
        return 'rational'
    frame=row['frame']
    test(len(frame)==len(set(frame))==4 and set(frame)<=LABELS,'Invalid frame')
    test(all(not zero(t) for t in itertools.combinations(frame,3)),'Frame must be in general position')
    cols=dict(zip(frame,((ONE,ZERO,ZERO),(ZERO,ONE,ZERO),(ZERO,ZERO,ONE),(ONE,ONE,ONE))))
    n=0
    def var():
        nonlocal n
        test(n<4,'Certificate requires more than four formal parameters')
        mon=tuple(int(j==n) for j in range(4));n+=1
        return {mon:1}
    for i,lines in row['steps']:
        test(i in LABELS and i not in cols,'Repeated or out-of-range new point')
        test(len(lines)<=2,'Too many lines in a construction step')
        for pair in lines:
            test(len(pair)==len(set(pair))==2 and all(j in cols for j in pair),'Invalid old pair')
            test(zero([i,*pair]),'Selected line does not contain its new point')
        if not lines:
            test(not zero([i,frame[1],frame[2]]),'Missing nonzero first-coordinate condition')
            p=(ONE,var(),var())
        elif len(lines)==1:
            a,b=lines[0];u=var()
            p=tuple(add(y,mul(u,z)) for y,z in zip(cols[a],cols[b]))
        else:
            labels=set(lines[0]+lines[1])
            test(any(not zero(t) for t in itertools.combinations(labels,3)),'Selected secants coincide')
            p=cross(*(cross(cols[a],cols[b]) for a,b in lines))
        cols[i]=p
    test(set(cols)==LABELS,'Incomplete construction')
    def determinant(tr):
        t=tuple(tr)
        test(t in TRIPLES,'Invalid determinant index')
        return bracket(*(cols[i] for i in t))
    t=tuple(row['triple']);q=determinant(t)
    if 'factors' not in row:
        test(t not in flat and not q,'Required basis must vanish identically')
        return 'forcedIncidence'
    test(t in flat and q,'Factor certificate must use a nonconstant or nonzero-unit prescribed incidence')
    unit=Fraction(*row['unit']);test(unit,'Zero scalar unit')
    product={ORIGIN:unit}
    for encoded,power,basis in row['factors']:
        f={}
        for *m,a,b in encoded:
            test(len(m)==4 and all(isinstance(i,int) and i>=0 for i in m),'Invalid monomial')
            key=tuple(m)
            test(key not in f,'Repeated monomial')
            f[key]=Fraction(a,b)
        test(f and all(f.values()) and isinstance(power,int) and power>=1,'Invalid factor')
        test(tuple(basis) not in flat and divides(f,determinant(basis)),'Factor must divide a required basis')
        for _ in range(power):product=mul(product,f)
    test(q==product,'Incorrect forbidden-factor product')
    return 'forcedFactor'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalogue',type=Path,help='Optional unsigned join with the initial unknown statuses')
    args=parser.parse_args()
    rows=json.loads((HERE/'certificates.json').read_bytes())
    keys={r['shape'] for r in rows}
    test(len(rows)==len(keys),'Repeated certificate key')
    if args.catalogue:
        source=json.loads(args.catalogue.read_bytes())
        test(keys=={s for s,v in source.items() if v['status']=='unknown'},'Initial unknown set mismatch')
    counts=Counter(verify(r) for r in rows)
    test(counts=={'rational':1,'forcedIncidence':95,'forcedFactor':11},'Classification count mismatch')
    print(json.dumps(counts,sort_keys=True))


if __name__=='__main__':main()
