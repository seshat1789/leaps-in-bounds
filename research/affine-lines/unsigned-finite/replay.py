"""Check ten-point characteristic sets using integral projective charts and finite fields."""
import argparse
import hashlib
import itertools
import json
import lzma
from collections import Counter
from pathlib import Path
import sympy as sp
from sympy.polys.rings import ring

HERE=Path(__file__).resolve().parent
T=tuple(itertools.combinations(range(10),3))
S=sorted(T,key=lambda t:t[::-1])
R,*variables=ring('a,b,c,d,e,f,g,h',sp.ZZ)

def require(condition):
    if not condition:raise ValueError('Certificate verification failed')

def cross(u,v):
    return tuple(u[i]*v[j]-u[j]*v[i] for i,j in ((1,2),(2,0),(0,1)))

def det(a,b,c):
    return sum(x*y for x,y in zip(cross(a,b),c))

def brackets(r,Z):
    frame=r['frame']
    require(len(set(frame))==len(frame)==4 and all(tuple(sorted(t)) not in Z for t in itertools.combinations(frame,3)))
    pts={i:tuple(map(R,p)) for i,p in zip(frame,[(1,0,0),(0,1,0),(0,0,1),(1,1,1)])}
    it=iter(variables)
    for i,ls in r['steps']:
        require(i not in pts and all(a!=b and a in pts and b in pts and tuple(sorted([a,b,i])) in Z for a,b in ls))
        if not ls:
            require(tuple(sorted([i,frame[1],frame[2]])) not in Z)
            column=(R.one,next(it),next(it))
        elif len(ls)==1:
            a,b=ls[0];u=next(it)
            column=tuple(x+u*y for x,y in zip(pts[a],pts[b]))
        else:
            require(len(ls)==2 and any(tuple(sorted(t)) not in Z for t in itertools.combinations(set(ls[0]+ls[1]),3)))
            column=cross(*(cross(pts[a],pts[b]) for a,b in ls))
        pts[i]=column
    require(set(pts)==set(range(10)))
    return {t:det(*(pts[i] for i in t)) for t in T}

def prime_caps(r,Z,polys):
    bases=[polys[t] for t in T if t not in Z]
    required=[r['triple']] if 'triple' in r else r['triples']
    allowed=set()
    residual=[]
    for tr in required:
        t=tuple(tr);q=polys[t]
        if t not in Z:
            require(len(required)==1 and not q)
            return []
        require(q)
        c,factors=q.factor_list()
        allowed.update(sp.factorint(abs(int(c))))
        remaining=[]
        for f,e in factors:
            # Exact integral division proves that a basis would vanish wherever f vanishes.
            if not any(B and not B.rem(f) and B.exquo(f)*f==B for B in bases):
                remaining.append(f)
        if len(required)==1:
            require(not remaining)
        else:
            require(len(remaining)==1)
            residual.append(remaining[0].as_expr())
    if residual:
        require(len(residual)==2)
        var,=set.union(*(v.free_symbols for v in residual))
        resultant=int(sp.resultant(*residual,var))
        require(resultant and resultant==r['resultant'])
        allowed.update(sp.factorint(abs(resultant)))
    return sorted(map(int,allowed))

def rejection(r,Z,polys,p):
    typ,tr=r['rejection'];t=tuple(tr)
    ring=R.clone(domain=sp.GF(p))
    q=ring.from_dict(polys[t].to_dict())
    if typ=='basis':
        require(t not in Z and not q)
    else:
        require(typ=='unit' and t in Z and q)
        for b in T:
            if b in Z:continue
            basis=ring.from_dict(polys[b].to_dict())
            require(basis)
            while not (factor:=q.gcd(basis)).is_ground:
                q=q.exquo(factor)
        require(q and q.is_ground)

def witness(r,Z,p):
    v=r['witness'];mod=v['mod']
    require(v['p']==p and mod[-1]==1 and all(0<=a<p for a in mod))
    # Irreducibility certifies a field. Compute every determinant using residue-polynomial arithmetic.
    X=sp.Symbol('X')
    pol=sp.Poly.from_list(mod[::-1],X,modulus=p)
    require(pol.degree()>=1 and pol.is_irreducible)
    degree=pol.degree();q=p**degree
    def decode(a):
        require(isinstance(a,int) and 0<=a<q)
        return sp.Poly.from_list([(a//p**i)%p for i in reversed(range(degree))],X,modulus=p)
    points=[[decode(a) for a in col] for col in v['points']]
    require(len(points)==10 and all(len(col)==3 for col in points))
    for t in T:
        a,b,c=(points[i] for i in t)
        value=a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
        require(value.rem(pol).is_zero==(t in Z))

def run(catalogue):
    data=catalogue.read_bytes()
    require(hashlib.sha256(data).hexdigest()=='5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49')
    source=lzma.decompress(data).decode('ascii').splitlines()
    packed=(HERE/'proofs.json.xz').read_bytes()
    records=json.loads(lzma.decompress(packed))
    require(len(records)==len({r['index'] for r in records})==len({r['shape'] for r in records})==230)
    counts=Counter()
    for r in records:
        Z={t for i,t in enumerate(T) if int(r['shape'],16)>>i&1}
        perm=r['labels']
        require(sorted(perm)==list(range(10)) and 0<=r['index']<len(source))
        require({tuple(sorted(perm[i] for i in t)) for t in Z}=={t for t,c in zip(S,source[r['index']]) if c=='0'})
        polys=brackets(r,Z)
        allowed=prime_caps(r,Z,polys)
        require(allowed==r['allowed'] and len(allowed)<=1)
        if not allowed:counts['empty']+=1
        elif 'rejection' in r:
            rejection(r,Z,polys,allowed[0]);counts['empty']+=1
        else:
            witness(r,Z,allowed[0]);counts[str(allowed[0])]+=1
    return dict(characteristic_sets=dict(sorted(counts.items())),matroids=len(records),positive_determinants=120*(len(records)-counts['empty']),proofs_sha256=hashlib.sha256(packed).hexdigest())
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    result=run(parser.parse_args().catalogue)
    require(result==json.loads((HERE/'reference.json').read_text()))
    print(json.dumps(result,indent=2))
