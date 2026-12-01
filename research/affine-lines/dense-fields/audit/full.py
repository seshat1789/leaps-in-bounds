"""Audit all rational witnesses, the two-parameter obstruction, and chart intervals."""
from verify import sp,t,lex,colex,cross,sgn,coeff,w,reduce,json,sys
from pathlib import Path
from itertools import combinations
def D(P):return [sum(u*v for u,v in zip(P[c],cross(P[a],P[b]))) for a,b,c in colex]
def make(r,params):
    z={tr for j,tr in enumerate(lex) if int(r['shape'],16)>>j&1}
    fr=r['frame'];assert all(v not in z for v in combinations(sorted(fr),3))
    P=dict(zip(fr,[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]));params=iter(params)
    for i,ls in r['steps']:
        assert i not in P and all(a in P and b in P and tuple(sorted((a,b,i))) in z for a,b in ls)
        a,b=ls[0]
        if len(ls)==1:
            s=next(params);v=[h+s*k for h,k in zip(P[a],P[b])]
        else:
            c,d=ls[1];assert any(q not in z for q in combinations(sorted({a,b,c,d}),3))
            v=cross(cross(P[a],P[b]),cross(P[c],P[d]))
        assert any(v)
        g=reduce(sp.gcd,v);P[i]=[sp.cancel(f/g) for f in v]
    assert len(P)==10 and next(params,None) is None
    return P,z
def orient(a,b):
    if a==b:return True
    for m in range(1024):
        if all((s==expected if ((m>>i)^(m>>j)^(m>>k))&1==0 else s.translate(str.maketrans('+-','-+'))==expected) for (i,j,k),s,expected in zip(colex,a,b)):return True
    return False
def special(r):
    x,y=sp.symbols('x y');P,z=make(r,[x,y])
    stated=[tuple(sp.sympify(v,locals={'x':x,'y':y}) for v in row) for row in r['points']]
    for i in P:
        assert all(h==0 for h in cross(P[i],stated[i]))
        factor=sp.cancel(next(b for a,b in zip(P[i],stated[i]) if a)/next(a for a in P[i] if a))
        assert factor.is_Rational and factor!=0
    A=list(map(sp.expand,D(stated)));eq=[a for tr,a in zip(colex,A) if tr in z];nz=[a for tr,a in zip(colex,A) if tr not in z]
    assert any(sp.cancel(a/(1+x)) in (1,-1) for a in nz)
    assert any(sp.cancel(a/x) in (1,-1) for a in nz)
    assert any(sp.cancel(a/((1+x)*(1+2*x*y))) in (1,-1) for a in eq)
    B=[sp.fraction(sp.cancel(a.subs(y,-1/(2*x)))) for a in A]
    g=reduce(sp.gcd,[a for tr,(a,b) in zip(colex,B) if tr in z])
    linear=[];quadratic=[]
    for f,m in sp.factor_list(g)[1]:
        q=sp.Poly(f,x)
        if q.degree()==1:linear.append(-q.nth(0)/q.nth(1))
        else:quadratic.append(q.monic())
    assert linear==[-sp.Rational(1,2)] and any(a.subs(x,linear[0])==0 for tr,(a,b) in zip(colex,B) if tr not in z)
    assert quadratic==[sp.Poly(x*x+x/2-sp.Rational(1,4),x,domain=sp.QQ)]
    f=sp.Poly(t*t+t/2-sp.Rational(1,4),t)
    words=[]
    for (lo,hi),m in f.intervals(eps=sp.Rational(1,16)):
        word=''
        for a,b in B:
            pn=sp.Poly((a*b).subs(x,t),t,domain=sp.QQ)
            assert not sp.Poly(b.subs(x,t),t).rem(f).is_zero
            word+=sgn(pn,f,lo,hi)
        words.append(word)
    assert sorted(words)==sorted(v['word'] for v in r['words'])
    return words
def main():
    src=Path(sys.argv[1]);rows=list(map(json.loads,(src/'results.jsonl').read_text().splitlines()))
    checked=[];families=0
    for r in rows:
        rational=[v for v in r.get('words',[]) if v['degree']==1]
        if not rational:continue
        if r['status']=='free':
            families+=1;P,z=make(r,[t] if any(len(ls)==1 for _,ls in r['steps']) else [])
            expr=list(map(sp.expand,D(P)))
            assert all((a==0)==(tr in z) for a,tr in zip(expr,colex))
            cut=sp.Poly(1,t,domain=sp.QQ)
            for a in expr:
                if a:cut=sp.lcm(cut,sp.Poly(a,t,domain=sp.QQ))
            cut=cut.sqf_part();samples=sorted(sp.Rational(v['root']) for v in rational)
            assert cut.count_roots()==len(samples)-1
            assert all(cut.eval(a) for a in samples) and all(cut.count_roots(a,b)==1 for a,b in zip(samples,samples[1:]))
        else:
            P={i:[coeff(c).as_expr() for c in col] for i,col in enumerate(r['points'])}
        for v in rational:
            u=sp.Rational(v['root']);p={i:[sp.sympify(c).subs(t,u) for c in col] for i,col in P.items()}
            word=''.join('0' if a==0 else '+' if a>0 else '-' for a in D(p));assert orient(word,v['word'])
            checked.append(dict(word=v['word'],rational=True))
    for a in map(json.loads,(w/'audited.jsonl').read_text().splitlines()):checked.append(dict(word=a['word'],rational=False))
    for word in special(json.loads((src/'special-result.json').read_text())):checked.append(dict(word=word,rational=False))
    (w/'all-checked.jsonl').write_bytes(''.join(json.dumps(a)+'\n' for a in checked).encode())
    print('Free families checked:',families,'Total word samples:',len(checked))
if __name__=='__main__':main()
