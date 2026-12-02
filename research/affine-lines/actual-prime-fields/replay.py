import argparse,importlib.util,itertools,json,math,sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from decision import generic
HERE=Path(__file__).parent.resolve()
read=lambda f:json.loads(f.read_bytes())
def require(a,msg):
    if not a:raise ValueError(msg)
def module(name,folder):
    sys.path.insert(0,str(folder));spec=importlib.util.spec_from_file_location(name,folder/'replay.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def factors(n):
    n=abs(int(n));out=set();d=2
    while d*d<=n:
        if n%d==0:out.add(d)
        while n%d==0:n//=d
        d+=1 if d==2 else 2
    if n>1:out.add(n)
    return out
def denominators(pr):
    out=set()
    def pair(q,unit=False):
        out.update(factors(q[1]))
        if unit:out.update(factors(q[0]))
    def polynomial(coeffs,cover=False):
        for m in coeffs:pair(m[-2:])
        if cover:pair(max(coeffs,key=lambda t:t[:-2])[-2:],True)
    def nonzero(unit,fs):
        pair(unit,True)
        for f,e,t in fs:polynomial(f,True)
    rel=pr['relation'];nonzero(rel['unit'],rel['factors']);polynomial(rel['vanishing'][0])
    if 'numerator' in pr:
        polynomial(pr['numerator']);polynomial(pr['multiplier']);nonzero(*pr['denominator'])
    return out
T=list(itertools.combinations(range(10),3))
def matrix(shape,P,p):
    require(len(P)==10 and all(len(c)==3 for c in P),'Wrong column count')
    mask=int(shape,16)
    for i,(a,b,c) in enumerate(T):
        x,y,z=P[a];d,e,f=P[b];g,h,j=P[c]
        v=x*(e*j-f*h)+y*(f*g-d*j)+z*(d*h-e*g)
        if (v%p==0)!=bool(mask>>i&1):return False
    return True
def enumerate_negative(shape,p,rel):
    fr=rel['frame'];steps=rel['steps'];n=sum(2-len(ls) for i,ls in steps)
    # The previously checked universal chart validates the chart axioms for this relabeling.
    def cross(a,b):return tuple((a[i]*b[j]-a[j]*b[i])%p for i,j in ((1,2),(2,0),(0,1)))
    tests={i:[] for i,ls in steps};old=fr[:];mask=int(shape,16)
    for i,ls in steps:
        for a,b in itertools.combinations(old,2):
            t=tuple(sorted((i,a,b)));tests[i].append((a,b,bool(mask>>T.index(t)&1)))
        old.append(i)
    for pars in itertools.product(range(p),repeat=n):
        vals=iter(pars);P=dict(zip(fr,((1,0,0),(0,1,0),(0,0,1),(1,1,1))))
        for i,ls in steps:
            if len(ls)==2:c=cross(*(cross(P[a],P[b]) for a,b in ls))
            elif ls:
                a,b=(P[v] for v in ls[0]);j=next(vals);c=tuple((u+j*v)%p for u,v in zip(a,b))
            else:c=(1,next(vals),next(vals))
            P[i]=c
            for a,b,zero in tests[i]:
                normal=cross(P[a],P[b]);d=sum(x*y for x,y in zip(c,normal))
                if (d%p==0)!=zero:break
            else:continue
            break
        else:return False
    return True
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--complex-sector',required=True,type=Path);ap.add_argument('--algebraic-closure',required=True,type=Path)
    a=ap.parse_args();Z=a.complex_sector.resolve();P=a.algebraic_closure.resolve()
    z=module('complex_replay',Z);fmod=module('prime_replay',P)
    original={r['shape']:r for r in read(Z/'complex.json')}
    conditions=read(Z/'field-conditions.json');cubics=read(P/'cubic-lower.json')
    models={r['shape']:r for r in read(P/'models.json')};models.update({r['shape']:r for r in read(HERE/'cubic-models.json')})
    for pr in conditions:z.field_condition(pr,original[pr['shape']])
    for pr in cubics:
        h=z.C.verify_relation(pr['relation']);require(isinstance(h,dict),'Expected cubic equation')
    conditions={r['shape']:r for r in conditions+cubics}
    algebra_bad={(r['shape'],r['p']):r for r in read(P/'modular-obstructions.json')}
    cases={(s,p):(method,rest) for s,p,method,*rest in read(HERE/'boundary.json')}
    rules=read(HERE/'rules.json');observed=set();methods=Counter();changes=Counter()
    require(len(rules)==len(conditions)==87 and set(rules)==set(conditions),'Type coverage mismatch')
    for s,pr in conditions.items():
        m=models[s];D=pr.get('field','cubic');need=denominators(pr);fmod.cofinite(m)
        if D=='cubic':
            j=pr['variable'];h=[0]*4
            for *ex,c,d in pr['relation']['vanishing'][0]:
                require(not any(e for k,e in enumerate(ex) if k!=j) and ex[j]<4,'Cubic is not univariate');h[ex[j]]=Fraction(c,d)
            den=math.lcm(*(x.denominator for x in h));H=[int(x*den) for x in h];content=math.gcd(*H);H=[q//content for q in H]
            require(H==m['f'],'Necessary cubic differs from sufficient coordinate modulus')
            criterion=H;need.update(factors(den*content))
        elif D=='Phi10':
            require(m['f']==[1,-1,1,-1,1],'Wrong cyclotomic modulus')
            criterion=D;need.update((2,5))
        else:
            c,b,a=m['f'];delta=b*b-4*a*c;q=Fraction(delta,D)
            require(q>0 and math.isqrt(q.numerator)**2==q.numerator and math.isqrt(q.denominator)**2==q.denominator,'Bad square class')
            need.update(factors(2*a*delta*D));criterion=D
        require(rules[s]['criterion']==criterion,'Unsigned rule mismatch')
        ovs={}
        for p in set(m['potential'])|need:
            method,rest=cases[s,p];methods[method]+=1;observed.add((s,p))
            if method=='points':require(matrix(s,rest[0],p),'Incorrect prime-field matrix');answer=True
            elif method=='size':require(p==2,'Cardinality argument only covers F2');answer=False
            elif method=='algebraicClosure':fmod.impossible(algebra_bad[s,p]);answer=False
            elif method=='necessity':require(p not in need and not generic(criterion,p),'Necessity test is inapplicable');answer=False
            elif method=='enumeration':require(enumerate_negative(s,p,pr['relation']),'Chart contains a realization');answer=False
            else:raise ValueError('Unknown exception method')
            if answer!=generic(criterion,p):ovs[str(p)]=answer;changes[p]+=1
        require(ovs==rules[s]['overrides'],'Finite override list mismatch')
    require(observed==set(cases),'Extra or missing boundary cases')
    print(json.dumps({'types':len(rules),'boundaryPairs':len(observed),'methods':methods,'overrides':changes},sort_keys=True))
if __name__=='__main__':main()
