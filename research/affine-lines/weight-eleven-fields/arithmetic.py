"""Certify the absence of rational realizations on the eleven listed incidence shapes."""
from fractions import Fraction
from itertools import combinations
from functools import reduce
from math import isqrt
from pathlib import Path
import json
import sympy as sp

X,Y=sp.symbols('x y')
LABELS=range(10)
TRIPLES=list(combinations(LABELS,3))
MODELS={'11.a3':([0,-1,1,0,0],5),'14.a5':([1,0,1,-1,0],6),'15.a7':([1,1,1,0,0],4)}
def cross(a,b):
    return [sp.expand(a[j]*b[k]-a[k]*b[j]) for j,k in ((1,2),(2,0),(0,1))]
def square(q):
    return q>=0 and isqrt(int(q.p))**2==q.p and isqrt(int(q.q))**2==q.q
def check(row):
    z={tr for j,tr in enumerate(TRIPLES) if int(row['shape'],16)>>j&1}
    P=[[sp.sympify(s,locals={'x':X,'y':Y}) for s in col] for col in row['points']]
    have=set(row['frame'])
    assert all(tr not in z for tr in combinations(sorted(have),3))
    assert [P[i] for i in row['frame']]==[[1,0,0],[0,1,0],[0,0,1],[1,1,1]]
    seed=iter((X,Y))
    for label,lines in row['steps']:
        assert label not in have
        for a,b in lines:assert a in have and b in have and tuple(sorted((label,a,b))) in z
        a,b=lines[0]
        if len(lines)==1:
            t=next(seed);raw=[v+t*q for v,q in zip(P[a],P[b])]
        else:
            c,d=lines[1];assert any(tr not in z for tr in combinations(sorted({a,b,c,d}),3))
            raw=cross(cross(P[a],P[b]),cross(P[c],P[d]))
        # Polynomial proportionality by a primitive triple, so the raw vector
        # can specialize to a nonzero vector only where the listed vector does.
        assert any(raw) and not any(cross(raw,P[label]))
        assert not sp.sympify(reduce(sp.gcd,P[label])).free_symbols
        have.add(label)
    assert len(have)==10 and next(seed,None) is None
    d={tr:sp.expand(sum(c*i for c,i in zip(cross(P[a],P[b]),P[h]))) for tr in TRIPLES for a,b,h in [tr]}
    assert all(d[k]!=0 for k in set(d)-z)
    u,v=(X,Y) if row['axis']=='y' else (Y,X)
    eq=sp.sympify(row['required'],locals={'x':X,'y':Y})
    nz={sp.Poly(f,X,Y).monic().as_expr() for tr,g in d.items() if tr not in z for f,n in sp.factor_list(g)[1]}
    norm=sp.Poly(eq,X,Y).monic().as_expr()
    assert any({sp.Poly(f,X,Y).monic().as_expr() for f,n in sp.factor_list(d[k])[1]}-nz=={norm} for k in z if d[k]!=0)
    poly=sp.Poly(eq,v);assert poly.degree()==2
    delta=poly.discriminant()
    H=sp.sympify(row['squarefree'],locals={'x':X,'y':Y})
    num,den=sp.fraction(sp.cancel(delta/H));r1,a1=sp.factor_list(num);r2,a2=sp.factor_list(den)
    assert square(sp.Rational(r1,r2)) and all(e%2==0 for _,e in a1+a2)
    exceptional=set(sp.Poly(num*den*poly.LC(),u).ground_roots())
    assert exceptional==set(map(sp.Rational,row['exceptional']))
    base=set(map(sp.Rational,row['rational_bases']))
    if row['model'] is None:
        assert H==5 and not base
    else:
        coeff,order=MODELS[row['model']]
        a1,a2,a3,a4,a6=coeff
        a,b,c,g=row['mobius'];assert a*g!=b*c
        L=a*u+b;M=c*u+g
        # Completing the square: (2y+a1*x+a3)^2 = cubic in x.
        identity=4*L**3*M+(a1*a1+4*a2)*L*L*M*M+(2*a1*a3+4*a4)*L*M**3+(a3*a3+4*a6)*M**4
        k=sp.Rational(row['scale']);assert k and sp.expand(H-k*k*identity)==0
        h=sp.Poly(H,u)
        assert h.degree() in (3,4) and h.gcd(h.diff()).degree()==0
        n=1 if h.degree()==3 else 2 if square(h.LC()) else 0
        for t in base:
            value=h.eval(t);assert square(value);n+=1 if value==0 else 2
        # Exact Mordell-Weil orders from Cremona's certified tables.
        assert n==order
    for t in base|exceptional:
        f=sp.Poly(eq.subs(u,t),v);assert not f.is_zero
        for h in f.ground_roots():
            assert any(g.subs({u:t,v:h})==0 for tr,g in d.items() if tr not in z) or any(d[tr].subs({u:t,v:h})!=0 for tr in z)
    return row['shape']
def all_shapes():
    rows=json.loads((Path(__file__).parent/'arithmetic.json').read_text())
    checked={check(r) for r in rows}
    assert len(checked)==len(rows)==11
    return checked
if __name__=='__main__':print('Verified',len(all_shapes()),'rationality obstructions.')
