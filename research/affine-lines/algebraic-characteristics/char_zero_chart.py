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
ORIGIN=(0,)*8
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
        test(n<8,'Certificate exceeds eight formal parameters')
        mon=tuple(int(j==n) for j in range(8));n+=1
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
    return cols,flat
def verify_relation(row):
    cols,flat=verify(row)
    def determinant(tr):
        t=tuple(tr)
        test(t in TRIPLES,'Invalid determinant index')
        return bracket(*(cols[i] for i in t))
    t=tuple(row['triple']);q=determinant(t)
    if 'factors' not in row:
        test(t not in flat and not q,'Required basis must vanish identically')
        return 'forcedIncidence'
    test(t in flat and q,'Factor certificate must use a nonconstant or nonzero-unit prescribed incidence')
    product=nonzero_product(row['unit'],row['factors'],cols,flat)
    h=None
    if 'vanishing' in row:
        encoded,power=row['vanishing']
        h=decode(encoded);test(h and isinstance(power,int) and power>=1,'Invalid vanishing factor')
        for _ in range(power):product=mul(product,h)
    test(q==product,'Incorrect determinant factorization')
    return h if h is not None else 'forcedFactor'


def decode(encoded):
    f={}
    for *m,a,b in encoded:
        test(len(m)==8 and all(isinstance(i,int) and i>=0 for i in m),'Invalid monomial')
        key=tuple(m)
        test(key not in f,'Repeated monomial')
        f[key]=Fraction(a,b)
    test(all(f.values()),'Zero coefficient in sparse polynomial')
    return f


def nonzero_product(scalar,factors,cols,flat):
    unit=Fraction(*scalar);test(unit,'Zero scalar unit')
    product={ORIGIN:unit}
    for encoded,power,basis in factors:
        f=decode(encoded)
        test(f and isinstance(power,int) and power>=1,'Invalid factor')
        t=tuple(basis)
        test(t in TRIPLES and t not in flat,'Cover must be a required basis')
        d=bracket(*(cols[j] for j in t))
        test(divides(f,d),'Factor must divide a required basis')
        for _ in range(power):product=mul(product,f)
    return product
