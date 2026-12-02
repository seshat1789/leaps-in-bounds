"""Check the exact characteristic sets over algebraic closures using integer arithmetic."""
import argparse
import hashlib
import itertools
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path
import modchart as C

HERE=Path(__file__).parent.resolve()
T=C.TRIPLES
def require(ok,msg):
    if not ok:raise ValueError(msg)
def trim(a):
    while a and not a[-1]:a.pop()
    return a
def add(a,b,sg=1):return trim([x+sg*y for x,y in itertools.zip_longest(a,b,fillvalue=0)])
def mul(a,b):
    v=[0]*(len(a)+len(b))
    for i,x in enumerate(a):
        for j,y in enumerate(b):v[i+j]+=x*y
    return trim(v)
def det(a,b,c,plus=add,times=mul):
    out=[]
    for i,j,k in ((0,1,2),(1,2,0),(2,0,1)):
        out=plus(out,times(a[i],plus(times(b[j],c[k]),times(b[k],c[j]),-1)))
    return out
def determinant(M):
    n=len(M);sg=1;old=1
    for i in range(n-1):
        if not M[i][i]:
            k=next((k for k in range(i+1,n) if M[k][i]),None)
            if k is None:return 0
            M[i],M[k]=M[k],M[i];sg=-sg
        for k in range(i+1,n):
            for j in range(i+1,n):
                q,mod=divmod(M[i][i]*M[k][j]-M[k][i]*M[i][j],old)
                require(not mod,'Nonexact determinant update');M[k][j]=q
        old=M[i][i]
    return sg*M[-1][-1]
def resultant(f,g):
    if not g:return 0
    m,n=len(f)-1,len(g)-1
    if n==0:return g[0]**m
    rows=[[0]*i+list(reversed(poly))+[0]*(k-i-1) for poly,k in ((f,n),(g,m)) for i in range(k)]
    return determinant(rows)
def cofinite(row):
    mask=int(row['shape'],16);f=row['f'];P=row['points'];bad=row['potential']
    require(len(f)>1 and f[-1] and math.gcd(*f)==1,'Expected a primitive nonconstant polynomial')
    require(all(p>1 and all(p%d for d in range(2,math.isqrt(p)+1)) for p in bad),'Nonprime exception')
    def cover(n):
        n=abs(n);require(n>0,'Zero integer bound')
        for p in bad:
            while n%p==0:n//=p
        require(n==1,'An exceptional prime divisor is absent')
    cover(f[-1])
    for j,tr in enumerate(T):
        g=det(*(P[i] for i in tr))
        if mask>>j&1:
            while len(g)>=len(f):
                t,m=divmod(g[-1],f[-1]);require(not m,'Prescribed determinant lacks integral factorization')
                d=len(g)-len(f)
                for k,v in enumerate(f):g[k+d]-=t*v
                trim(g)
            require(not g,'Incidence remainder is nonzero')
        else:cover(resultant(f,g))


class Finite:
    """A polynomial quotient of a prime field. A complete inverse table checks extension fields."""
    def __init__(self,p,e):
        self.p=p;self.e=e;self.size=p**e
        irr={2:[1,0,1,0,0,1],3:[1,-1,0,1],5:[-2,0,1],7:[1,0,1]}
        if e==1:
            self.plus=lambda a,b:(a+b)%p;self.times=lambda a,b:a*b%p
            self.neg=lambda a:(-a)%p;self.inv=lambda a:pow(a,-1,p)
            return
        f=irr[p];require(len(f)==e+1,'Unknown finite extension')
        R=range(self.size);pows=[p**j for j in range(e)]
        digit=[[v//k%p for k in pows] for v in R]
        def enc(a):return sum((n%p)*k for n,k in zip(a,pows))
        table=[[0]*self.size for _ in R];sums=[[0]*self.size for _ in R]
        for i,a in enumerate(digit):
            for j,b in enumerate(digit):
                a1=mul(a,b)
                while len(a1)>e:
                    t=a1[-1];d=len(a1)-len(f)
                    for k,v in enumerate(f):a1[d+k]-=t*v
                    trim(a1)
                table[i][j]=enc(a1);sums[i][j]=enc([x+y for x,y in zip(a,b)])
        self.times=lambda a,b:table[a][b];self.plus=lambda a,b:sums[a][b]
        neg=[row.index(0) for row in sums];self.neg=neg.__getitem__
        inv=[None]+[row.index(1) for row in table[1:]];self.inv=inv.__getitem__
    def padd(self,a,b,sg=1):
        return trim([self.plus(x,y if sg==1 else self.neg(y)) for x,y in itertools.zip_longest(a,b,fillvalue=0)])
    def pmul(self,a,b):
        r=[0]*(len(a)+len(b))
        for i,x in enumerate(a):
            for j,y in enumerate(b):r[i+j]=self.plus(r[i+j],self.times(x,y))
        return trim(r)
    def rem(self,a,b):
        q=a[:];iv=self.inv(b[-1])
        while len(q)>=len(b):
            d=len(q)-len(b);n=self.times(q[-1],iv)
            for i,c in enumerate(b):q[d+i]=self.plus(q[d+i],self.neg(self.times(n,c)))
            trim(q)
        return q
    def coprime(self,a,b):
        while b:a,b=b,self.rem(a,b)
        return len(a)==1


from functools import lru_cache
@lru_cache(maxsize=256)
def F(p,e):return Finite(p,e)
def modular_witness(row):
    s=int(row['shape'],16);K=F(row['p'],row['extension']);f=row['modulus'];P=row['points']
    require(len(f)>=2 and f[-1] and len(P)==10 and all(len(c)==3 for c in P),'Bad extension-field matrix')
    require(all(0<=v<K.size for poly in [f]+[q for col in P for q in col] for v in poly),'Invalid residue')
    for j,t in enumerate(T):
        r=K.rem(det(*(P[i] for i in t),plus=K.padd,times=K.pmul),f)
        if s>>j&1:require(not r,'Modular prescribed collinearity fails')
        else:require(K.coprime(f,r),'Modular basis fails at some root')


def decode(raw):return {tuple(m):a%C.MODULUS for *m,a in raw if a%C.MODULUS}
def rel(row):
    cols,z=C.verify(row);t=tuple(row['triple']);q=C.bracket(*(cols[j] for j in t))
    if 'covered' not in row:
        require(t not in z and not q,'Incorrect identically forced incidence');return
    require(t in z and q,'Invalid prescribed incidence')
    residue=decode(row['vanishing']) if 'vanishing' in row else {C.ORIGIN:row['unit']%C.MODULUS}
    require(residue and all(residue.values()),'Invalid remaining polynomial')
    prod=residue
    for raw,n,basis in row['covered']:
        a=decode(raw);b=tuple(basis);require(b in T and b not in z and n>=1,'Invalid basis cover')
        require(C.divides(a,C.bracket(*(cols[j] for j in b))),'Incorrect modular divisibility')
        for _ in range(n):prod=C.mul(prod,a)
    require(q==prod,'Incorrect modular factorization')
    return residue if 'vanishing' in row else None
def impossible(row):
    C.MODULUS=row['p']
    if 'relations' not in row:
        require(rel(row) is None,'Unresolved modular equation');return
    a,b=row['relations'];require(a['shape']==b['shape']==row['shape'] and a['frame']==b['frame'] and a['steps']==b['steps'],'Different incidence charts')
    h,k=rel(a),rel(b);aa,bb=map(decode,row['bezout'])
    require(C.add(C.mul(aa,h),C.mul(bb,k))==C.ONE,'Modular equations may share a zero')


def main():
    read=lambda name:json.loads((HERE/name).read_bytes())
    rows=read('models.json');positive=read('modular-models.json');negative=read('modular-obstructions.json')
    expected={(r['shape'],p) for r in rows for p in r['potential']};actual={(r['shape'],r['p']) for r in positive+negative}
    require(len(actual)==len(positive)+len(negative) and actual==expected,'Exceptional pair coverage mismatch')
    excluded={r['shape']:[] for r in rows};require(len(excluded)==len(rows)==122,'Unexpected unsigned universe')
    for r in rows:cofinite(r)
    for r in positive:modular_witness(r)
    for r in negative:
        impossible(r);excluded[r['shape']].append(r['p'])
    excluded={s:sorted(ps) for s,ps in excluded.items()}
    require(excluded==read('excluded-primes.json'),'Exclusion table disagrees')
    print(json.dumps({'shapes':len(rows),'exceptionalPairs':len(expected),'rescued':len(positive),'impossible':len(negative),'excludedPrimeFrequencies':Counter(p for ps in excluded.values() for p in ps)},sort_keys=True))
if __name__=='__main__':main()
