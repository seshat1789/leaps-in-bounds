"""Check the possible positive characteristics of rational catalogue matroids using integer coefficient charts."""
import argparse,hashlib,itertools,json,lzma,math
from collections import Counter
from pathlib import Path
TRIPLES=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1])
ZERO={};ONE={0:1}
def add(a,b,sgn=1):
    out=a.copy()
    for m,c in b.items():
        val=out.get(m,0)+sgn*c
        if val:out[m]=val
        elif m in out:del out[m]
    return out
def mul(a,b):
    if not a or not b:return {}
    res={}
    for i,x in a.items():
        for j,y in b.items():res[i+j]=res.get(i+j,0)+x*y
    return {i:x for i,x in res.items() if x}
def cross(a,b):return tuple(add(mul(a[i-2],b[i-1]),mul(a[i-1],b[i-2]),-1) for i in range(3))
def det(a,b,c):return add(add(mul(a[0],add(mul(b[1],c[2]),mul(b[2],c[1]),-1)),mul(a[1],add(mul(b[2],c[0]),mul(b[0],c[2]),-1))),mul(a[2],add(mul(b[0],c[1]),mul(b[1],c[0]),-1)))
def pfactors(v):
    ans=set();d=2
    while d*d<=v:
        if v%d==0:ans.add(d)
        while v%d==0:v//=d
        d+=1
    if v>1:ans.add(v)
    return ans
def chart(word,frame,steps):
    assert set(word)<=set('0*') and len(word)==120
    zero={t for t,c in zip(TRIPLES,word) if c=='0'}
    assert len(frame)==len(set(frame))==4 and not any(t in zero for t in itertools.combinations(sorted(frame),3))
    pts=dict(zip(frame,[(ONE,ZERO,ZERO),(ZERO,ONE,ZERO),(ZERO,ZERO,ONE),(ONE,ONE,ONE)]))
    # Packed monomials in base 65536. At each of six steps total degree grows at most
    # fourfold (or to 1 from 0); a bracket multiplies at most three such columns.
    var=iter([{1<<(16*j):1} for j in range(12)])
    for i,ls in steps:
        assert i in range(10) and i not in pts and len(ls)<=2
        for a,b in ls:assert a!=b and a in pts and b in pts and tuple(sorted((i,a,b))) in zero
        if not ls:
            assert tuple(sorted((frame[1],frame[2],i))) not in zero
            p=(ONE,next(var),next(var))
        elif len(ls)==1:
            a,b=ls[0];t=next(var);p=tuple(add(x,mul(t,y)) for x,y in zip(pts[a],pts[b]))
        else:
            assert any(q not in zero for q in itertools.combinations(sorted(set(ls[0]+ls[1])),3))
            p=cross(*(cross(pts[a],pts[b]) for a,b in ls))
        pts[i]=p
    assert set(pts)==set(range(10))
    return [det(*(pts[j] for j in tr)) for tr in TRIPLES]
def verify_generic(word,frame,steps,pr):
    ds=chart(word,frame,steps);bad=set()
    for s,d in zip(word,ds):
        assert (s=='0')==(not d)
        if d:bad|=pfactors(math.gcd(*d.values()))
    assert sorted(bad)==pr
    return tuple(pr)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalogue',type=Path);p.add_argument('charts',type=Path)
    a=p.parse_args();cat=lzma.decompress(a.catalogue.read_bytes()).decode().splitlines();cnt=Counter();seen=set()
    for line in a.charts.open():
        i,fr,st,pr=json.loads(line);assert i not in seen;seen.add(i)
        cnt[verify_generic(cat[i],fr,st,pr)]+=1
    print(cnt)
