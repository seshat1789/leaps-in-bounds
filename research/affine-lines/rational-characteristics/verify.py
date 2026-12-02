"""Verify all cofinite characteristic sets over algebraic closures for the 4,897 rational MMIB matroids."""
import argparse,hashlib,itertools,json,lzma,math
from collections import Counter
from pathlib import Path
import audit,fp
HERE=Path(__file__).resolve().parent
def check(condition,message):
    if not condition:raise ValueError(message)
def read_xz(path,digest):
    data=path.read_bytes();check(hashlib.sha256(data).hexdigest()==digest,'Unexpected compressed input '+str(path))
    return lzma.decompress(data)
def modpoly(a,p):return {m:v%p for m,v in a.items() if v%p}
def divides(g,h,p):
    check(bool(g) and bool(h),'Divisibility requires nonzero factor and basis')
    i=max(g)
    while h:
        j=max(h)
        if any((j>>(16*k)&65535)<(i>>(16*k)&65535) for k in range(12)):return False
        t=h[j]*pow(g[i],-1,p)%p
        h=modpoly(audit.add(h,audit.mul(g,{j-i:t}),-1),p)
    return True
def negative(word,p,fr,st,proof):
    ds=[modpoly(v,p) for v in audit.chart(word,fr,st)]
    mode,i,*args=proof
    if mode=='basis':
        assert word[i]=='*' and not ds[i] and not args;return
    assert mode=='product' and word[i]=='0'
    unit,factors=args;assert 0<unit<p
    v={0:unit}
    for j,f in factors:
        q={m:c for m,c in f}
        assert len(q)==len(f) and all(0<=m<1<<192 and 0<c<p for m,c in q.items())
        assert word[j]=='*' and divides(q,ds[j],p)
        v=modpoly(audit.mul(v,q),p)
    assert v==ds[i]
def positive(word,p,mod,mat):
    mod=fp.trim(mod,p)
    assert not mod or len(mod)>=2
    assert len(mat)==10 and all(len(col)==3 for col in mat)
    mat=[[fp.trim(v,p) for v in col] for col in mat]
    for s,tr in zip(word,audit.TRIPLES):
        d=fp.det(*(mat[i] for i in tr),p)
        if not mod:assert bool(d)==(s=='*')
        elif s=='*':assert fp.gcd(d,mod,p)==(1,)
        else:assert not fp.div(d,mod,p)[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path);parser.add_argument('rational_matrices',type=Path);a=parser.parse_args()
    words=read_xz(a.catalogue,'5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49').decode().splitlines()
    ref=json.loads((HERE/'reference.json').read_text())
    rows=read_xz(a.rational_matrices,'77af047ef6ff4689654a699c996a8a101115e9524d9c0514f5336cc92f1d2a6f').splitlines()
    mats={}
    for l in rows:
        i,*v=map(int,l.split());assert i not in mats and len(v)==30;mats[i]=[v[3*j:3*j+3] for j in range(10)]
    proof=json.loads(lzma.decompress((HERE/'proofs.json.xz').read_bytes()))
    excluded={}
    for i,fr,st,pr in proof['generic']:
        assert i in mats and i not in excluded
        excluded[i]=set(audit.verify_generic(words[i],fr,st,pr))
    for i in proof['pencil']:
        assert i in mats and i not in excluded
        zero={tr for s,tr in zip(words[i],audit.TRIPLES) if s=='0'}
        assert any(zero==set(itertools.combinations(sorted(set(range(10))-{j}),3)) for j in range(10))
        excluded[i]=set()
    pending=set()
    for i in set(mats)-set(excluded):
        excluded[i]=set()
        for s,(a,b,c) in zip(words[i],audit.TRIPLES):
            x,y,z=mats[i][a],mats[i][b],mats[i][c]
            d=sum(x[j]*(y[j-2]*z[j-1]-y[j-1]*z[j-2]) for j in range(3));assert bool(d)==(s=='*')
            pending.update((i,p) for p in audit.pfactors(abs(d)))
    for i,p,mod,M in proof['positive']:
        pending.remove((i,p));positive(words[i],p,mod,M)
    for i,p,fr,st,pr in proof['negative']:
        pending.remove((i,p));negative(words[i],p,fr,st,pr);excluded[i].add(p)
    assert not pending and set(excluded)==set(mats) and len(mats)==4897
    histogram=Counter(','.join(map(str,sorted(pr))) or 'none' for pr in excluded.values())
    result={'excludedPrimesHistogram':histogram,'exceptionRows':{str(i):sorted(pr) for i,pr in excluded.items() if pr}}
    assert result==ref
    print(json.dumps(histogram,sort_keys=True),'all 4,897 verified')
if __name__=='__main__':main()
