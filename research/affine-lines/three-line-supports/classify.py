import itertools,json,sys,math
from fractions import Fraction
from functools import reduce
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
w=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
T=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1]);idx={t:i for i,t in enumerate(T)}
def sign(d):return int(d>0)-int(d<0)
def parity(q):return (-1)**sum(a>b for a,b in itertools.combinations(q,2))
def det(a,b,c):return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
def integer(x):
 q=[Fraction(float(i)).limit_denominator(100000) for i in x]
 den=math.lcm(*(v.denominator for v in q))
 return [int(i*den) for i in q],den
def lp(rows,rhs):
 n=len(rows[0]);a=np.asarray(rows,dtype=float);b=np.asarray(rhs,dtype=float)
 r=linprog(np.zeros(n),A_ub=-a,b_ub=-b,bounds=(None,None),method='highs')
 if r.success:
    sol,d=integer(r.x)
    assert all(sum(x*y for x,y in zip(row,sol))>=z*d for row,z in zip(rows,rhs))
    return sol,None
 r=linprog(np.zeros(len(rows)),A_eq=np.vstack((a.T,b)),b_eq=[0]*n+[1],bounds=(0,None),method='highs')
 assert r.success
 mult,d=integer(r.x);assert min(mult)>=0 and sum(x*y for x,y in zip(mult,rhs))==d and all(sum(x*r[i] for x,r in zip(mult,rows))==0 for i in range(n))
 return None,[(i,v) for i,v in enumerate(mult) if v]
def ch(wd,tr):return ('-0+'.index(wd[idx[tuple(sorted(tr))]])-1)*parity(tr)
def normalize(V):return [[v//math.gcd(*p) for v in p] for p in V]
def test(r):
 word=r['word'];q=lambda i,j,k:ch(word,(i,j,k));lines={t:set(t) for t in itertools.combinations(range(10),2)}
 for t,s in zip(T,word):
    if s=='0':
      for ij in itertools.combinations(t,2):lines[ij].update(t)
 flats=sorted({tuple(sorted(x)) for x in lines.values() if len(x)==4})
 A,B,C=map(set,flats);common=A&B&C
 rows=[];rhs=[]
 def constrain(v,s):
    if not any(v):
        assert not s
    elif s:
        rows.append([s*t for t in v]);rhs.append(1)
    else:
        rows.extend([v,[-t for t in v]]);rhs.extend([0,0])
 if common:
    D,=common
    kind='parallel'
    X={i:k for k,L in enumerate((A,B,C)) for i in L if i!=D}
    ref=min(X)
    for sd in (1,-1):
     for start in (1,-1):
        gauge={D:sd,ref:start}
        for u in [ref]+list(X):
            if u not in gauge:continue
            for v in X:
                if X[u]!=X[v]:
                    gauge.setdefault(v,gauge[u]*sd*q(D,u,v)*sign(X[v]-X[u]))
        if len(gauge)==10 and all(gauge[i]*gauge[j]*sd*q(D,i,j)==sign(X[j]-X[i]) for i,j in itertools.combinations(X,2)):break
     else:continue
     break
    else:raise ValueError('incompatible parallel order')
    for i,j,k in T:
        if D in (i,j,k):continue
        row=[0]*10;row[i]=X[k]-X[j];row[j]=X[i]-X[k];row[k]=X[j]-X[i]
        constrain(row,q(i,j,k)*gauge[i]*gauge[j]*gauge[k])
    ex,cert=lp(rows,rhs)
    if ex is None:return kind,None,cert
    V=[[X[i],ex[i],1] if i!=D else [0,1,0] for i in range(10)]
 else:
    kind='triangle'
    mid=next(L for L in (A,B,C) if all(L&M for M in (A,B,C)))
    lx,ly=(M for M in (A,B,C) if M!=mid)
    a,=lx&mid;b,=ly&mid
    X=lx-{a};Y=ly-{b};M=mid-{a,b}
    gauge={a:1,b:1}
    gauge.update({i:q(a,b,i) for i in X|Y})
    p=min(X)
    gauge.update({i:q(i,b,p)*gauge[p] for i in M})
    chi=lambda i,j,k:q(i,j,k)*gauge[i]*gauge[j]*gauge[k]
    # Each nonconstant coordinate has absolute value 2**ex[i]. Symbols encode signed variables.
    V=[None]*10;one=(1,-1)
    V[a]=[one,None,None];V[b]=[None,one,None]
    for i in X:V[i]=[(-chi(b,i,min(Y)),i),None,one]
    for i in Y:V[i]=[None,(-chi(a,min(X),i),i),one]
    for i in M:V[i]=[one,(chi(a,i,min(X)),i),None]
    for tr in T:
        terms=[]
        for pi in itertools.permutations(range(3)):
            vs=[V[i][j] for i,j in zip(tr,pi)]
            if None in vs:continue
            s=parity(pi)*math.prod(t for t,j in vs);row=[0]*10
            for t,j in vs:
                if j>=0:row[j]+=1
            terms.append((s,row))
        desired=chi(*tr)
        if not terms:
            assert desired==0;continue
        if all(s==terms[0][0] for s,row in terms):
            assert desired==terms[0][0];continue
        assert len(terms)==2
        (a1,v1),(a2,v2)=terms
        constrain([a1*(r-s) for r,s in zip(v1,v2)],desired)
    ex,cert=lp(rows,rhs)
    if ex is None:return kind,None,cert
    V=[[Fraction(0) if z is None else z[0]*Fraction(2)**(ex[z[1]] if z[1]>=0 else 0) for z in col] for col in V]
    V=[[int(v*math.lcm(*(t.denominator for t in row))) for v in row] for row in V]
 V=normalize([[gauge[i]*s for s in col] for i,col in enumerate(V)])
 assert all(sign(det(*(V[i] for i in tr)))==q(*tr) for tr in T)
 return kind,V,None
if __name__=='__main__':
 from collections import Counter
 summary=Counter()
 with (w/'fields.jsonl').open('w',buffering=1) as out:
    for s in (w/'classes.jsonl').open():
        r=json.loads(s);kind,V,cert=test(r);summary[kind,V is not None]+=1
        print(json.dumps(dict(key=r['key'],kind=kind,points=V,dual=cert),separators=(',',':')),file=out)
 print(summary)
