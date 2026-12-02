"""Audit field obstructions in all ten-point projective frame subsets on the ten cubic supports."""
import argparse
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
import sympy as sp
from sympy.polys.rings import ring

R,t=ring('t',sp.ZZ)
LABELS=tuple(range(10))
LEX=list(itertools.combinations(LABELS,3))
COLEX=sorted(LEX,key=lambda v:v[::-1])
def cross(p,q):
    return [p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]]
def primitive(p):
    g=R.zero
    for v in p:g=g.gcd(v)
    assert g
    return tuple(x.exquo(g) for x in p)
def plans(zero):
    flats=set()
    for a,b in itertools.combinations(LABELS,2):
        line=frozenset({a,b}|{c for c in LABELS if tuple(sorted((a,b,c))) in zero})
        if len(line)>2:flats.add(line)
    def lines(i,done):
        return sorted([tuple(sorted(f & done,reverse=True)[:2]) for f in flats if i in f and len(f & done)>=2],reverse=True)
    def close(done,steps):
        while len(done)<10:
            options=[(len(ls),i,ls) for i in LABELS if i not in done for ls in [lines(i,done)]]
            number,i,ls=max(options)
            if number<2:break
            done.add(i);steps.append((i,ls[:2]))
    for frame in itertools.combinations(reversed(LABELS),4):
        if any(tuple(sorted(k)) in zero for k in itertools.combinations(frame,3)):continue
        done=set(frame);steps=[]
        close(done,steps)
        for i in reversed(LABELS):
            if i in done:continue
            for line in lines(i,done):
                pts=done|{i};s=steps+[(i,[line])]
                close(pts,s)
                if len(pts)==10:yield frame,s
def build(plan,zero):
    frame,steps=plan
    basis=((1,0,0),(0,1,0),(0,0,1),(1,1,1))
    p={i:tuple(R(x) for x in v) for i,v in zip(frame,basis)}
    for label,lines in steps:
        a,b=lines[0]
        if len(lines)==1:
            raw=[x+t*y for x,y in zip(p[a],p[b])]
        else:
            c,d=lines[1]
            raw=cross(cross(p[a],p[b]),cross(p[c],p[d]))
        p[label]=primitive(raw)
    line={(a,b):cross(p[a],p[b]) for a,b in itertools.combinations(LABELS,2)}
    det={tr:sum((u*v for u,v in zip(line[a,b],p[c])),R.zero) for tr in COLEX for a,b,c in [tr]}
    assert all(v for tr,v in det.items() if tr not in zero)
    g=R.zero
    for tr in zero:
        g=g.gcd(det[tr])
    assert g
    accepted=[]
    for f,m in g.factor_list()[1]:
        if all(v.rem(f) for tr,v in det.items() if tr not in zero):
            accepted.append(f)
    assert len(accepted)==1 and accepted[0].degree()==3
    return p,det,accepted[0]
def coefficients(p):
    return [int(p.get((j,),0)) for j in range(p.degree()+1)] if p else []
def mod_prime_certificate(poly):
    for prime in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97):
        if poly[-1]%prime and all(sum(a*r**j for j,a in enumerate(poly))%prime for r in range(prime)):return prime
    raise AssertionError('no irreducible cubic reduction in search range')
def signs(f,det):
    x=sp.Symbol('t')
    q=sp.Poly(f.as_expr(),x)
    intervals=q.intervals(eps=sp.Rational(1,100))
    result=[]
    for (lo,hi),m in intervals:
        rr=[sp.Poly(d.rem(f).as_expr(),x) for d in det.values()]
        while any(not h.is_zero and (h.eval(lo)*h.eval(hi)<=0 or h.count_roots(lo,hi)) for h in rr):
            lo,hi=q.refine_root(lo,hi,steps=4)
        word=''.join('0' if h.is_zero else '+' if h.eval((lo+hi)/2)>0 else '-' for h in rr)
        result.append(dict(word=word,interval=[str(lo),str(hi)]))
    return result
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--all-frames',action='store_true')
    a=parser.parse_args();a.output.mkdir(exist_ok=True,parents=True)
    classes=[r for r in map(json.loads,a.catalog.read_text().splitlines()) if r['degree']==3]
    assert len(classes)==len({r['shape'] for r in classes})==10
    summaries=[];samples=[];allpolys=[]
    for row in classes:
        zero={v for i,v in enumerate(LEX) if int(row['shape'],16)>>i&1}
        ps=list(plans(zero))
        if not a.all_frames:ps=ps[:1]
        assert ps
        frames=set()
        for j,plan in enumerate(ps):
            columns,det,f=build(plan,zero)
            coeff=coefficients(f);prime=mod_prime_certificate(coeff)
            allpolys.append([row['shape'],plan[0],plan[1],coeff,prime])
            frames.add(plan[0])
            if j==0:
                samples.append(dict(shape=row['shape'],key=row['key'],frame=plan[0],steps=plan[1],polynomial=coeff,
                                    prime=prime,columns=[[coefficients(v) for v in columns[i]] for i in LABELS],
                                    roots=signs(f,det),marks=row['marks'],chamberOrbits=row['orbits']))
        summaries.append(dict(shape=row['shape'],frames=len(frames),charts=len(ps)))
        print(row['shape'],len(frames),len(ps),flush=True)
    for name,value in [('cubic',samples),('charts',summaries)]:
        (a.output/(name+'.json')).write_bytes((json.dumps(value,indent=2)+'\n').encode())
    data=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in allpolys).encode()
    (a.output/'charts.sha256').write_bytes((hashlib.sha256(data).hexdigest()+'\n').encode())
if __name__=='__main__':main()
