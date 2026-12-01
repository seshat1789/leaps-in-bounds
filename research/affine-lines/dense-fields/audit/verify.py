"""Audit the polynomial certificate without invoking its parameter search or its algebraic-root sign evaluator."""
import itertools,json,sys
from pathlib import Path
from collections import Counter
from functools import reduce
from math import gcd
w=Path(__file__).parent
try:import sympy as sp
except ImportError:
    sys.path.insert(0,str(w.parents[1]/'vendor'));import sympy as sp
t=sp.symbols('t')
lex=list(itertools.combinations(range(10),3))
colex=sorted(lex,key=lambda a:a[::-1])
def cross(a,b):return tuple(sp.expand(a[j]*b[k]-a[k]*b[j]) for j,k in ((1,2),(2,0),(0,1)))
def det(a,b,c):return sp.Poly(sum(x*y for x,y in zip(c,cross(a,b))),t,domain=sp.QQ)
def coeff(q):return sp.Poly.from_list(list(reversed(q)),t,domain=sp.QQ) if q else sp.Poly(0,t,domain=sp.QQ)
def sgn(p,f,a,b):
    q=p.rem(f)
    if q.is_zero:return '0'
    while True:
        lo=hi=sp.S.Zero
        for c in q.all_coeffs():
            vals=(a*lo,a*hi,b*lo,b*hi)
            lo=min(vals)+c;hi=max(vals)+c
        if lo>0:return '+'
        if hi<0:return '-'
        a,b=f.refine_root(a,b,steps=2)
def run(r):
    z={tr for j,tr in enumerate(lex) if int(r['shape'],16)>>j&1}
    P=[tuple(coeff(c).as_expr() for c in row) for row in r['points']]
    have=set(r['frame'])
    assert all(v not in z for v in itertools.combinations(sorted(have),3))
    assert [P[i] for i in r['frame']]==[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]
    seeds=0
    for i,ls in r['steps']:
        assert i not in have
        for a,b in ls:assert a in have and b in have and tuple(sorted((i,a,b))) in z
        a,b=ls[0]
        if len(ls)==1:
            seeds+=1;q=tuple(x+t*y for x,y in zip(P[a],P[b]))
        else:
            c,d=ls[1]
            assert any(tr not in z for tr in itertools.combinations(sorted({a,b,c,d}),3))
            q=cross(cross(P[a],P[b]),cross(P[c],P[d]))
        assert any(q) and not any(cross(q,P[i]))
        assert sp.degree(reduce(sp.gcd,P[i]),t)==0
        have.add(i)
    assert seeds==1 and len(have)==10
    D=[det(P[a],P[b],P[c]) for a,b,c in colex]
    gz=reduce(sp.gcd,[v for s,v in zip(colex,D) if s in z]); factors=[]
    for f,mul in gz.factor_list()[1]:
        if all(not p.rem(f).is_zero for s,p in zip(colex,D) if s not in z):factors.append(f.monic())
    assert set(factors)=={coeff(c).monic() for c in r['poly']} and all(f.degree()>1 for f in factors)
    words=[]
    for f in factors:
        assert f.degree() in (2,3) and f.is_irreducible
        for (a,b),mult in f.intervals(eps=sp.Rational(1,16)):
            assert mult==1
            words.append(''.join(sgn(p,f,a,b) for p in D))
    assert sorted(words)==sorted(x['word'] for x in r['words'])
    return words
def main():
    source=Path(sys.argv[1]);out=[]
    for r in map(json.loads,source.read_text().splitlines()):
        if not any(x['degree']>1 for x in r.get('words',[])):continue
        for word in run(r):out.append(dict(shape=r['shape'],word=word,polynomials=r['poly']))
    (w/'audited.jsonl').write_bytes(''.join(json.dumps(a,separators=(',',':'))+'\n' for a in out).encode())
    print(len(out),'real-root models on',len(set(a['shape'] for a in out)),'incidence shapes')
if __name__=='__main__':main()
