"""Enumerate all ten-point projective restrictions over GF(3), GF(4) and GF(5)."""
import argparse,hashlib,itertools,json,lzma
from collections import Counter,defaultdict
from math import comb
from pathlib import Path
import networkx as nx

HERE=Path(__file__).resolve().parent
T=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1])
def plane(q):
    def prod(x,y):
        if q!=4:return x*y%q
        return (x if y&1 else 0)^(((x<<1)^(7 if x&2 else 0)) if y&2 else 0)
    def plus(x,y):return x^y if q==4 else (x+y)%q
    neg=lambda x:x if q==4 else (-x)%q
    mul=[[prod(a,b) for b in range(q)] for a in range(q)]
    div=[[next((z for z in range(q) if b and mul[z][b]==a),0) for b in range(q)] for a in range(q)]
    vec=[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]
    raw=list(itertools.product(range(q),repeat=3))
    def normalize(v):
        t=next(a for a in v if a)
        return tuple(div[a][t] for a in v)
    vec+=sorted({normalize(v) for v in raw if any(v)}-set(vec))
    norm={v:vec.index(normalize(v)) for v in raw if any(v)}
    def det(A,B,C):
        return plus(plus(prod(A[0],plus(prod(B[1],C[2]),neg(prod(B[2],C[1])))),
                         prod(A[1],plus(prod(B[2],C[0]),neg(prod(B[0],C[2]))))),
                         prod(A[2],plus(prod(B[0],C[1]),neg(prod(B[1],C[0])))))
    D=[[[det(a,b,c) for c in vec] for b in vec] for a in vec]
    def image(a,b,c,d,p):
        return norm[div[D[b][c][p]][D[b][c][d]],div[D[c][a][p]][D[c][a][d]],div[D[a][b][p]][D[a][b][d]]]
    return vec,D,image
def graph(edges):
    G=nx.Graph()
    G.add_nodes_from(range(10),point=True)
    for i,t in enumerate(edges):
        G.add_node(i+10,point=False);G.add_edges_from((i+10,v) for v in t)
    return G
def signature(edges):
    # Isomorphism-invariant fast index; all accepted matches use exact graph isomorphism.
    deg=Counter(v for e in edges for v in e)
    return tuple(sorted(tuple(sorted(deg[v] for v in e)) for e in edges))
def catalogue(path):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49'
    cat=defaultdict(list)
    for i,word in enumerate(lzma.decompress(raw).decode().splitlines()):
        bases=[t for t,ch in zip(T,word) if ch=='*']
        if len({e for t in bases for e in itertools.combinations(t,2)})!=45:continue
        zeros=[t for t,ch in zip(T,word) if ch=='0']
        cat[signature(zeros)].append((i,zeros))
    return cat
def classify(q,cat):
    vec,D,image=plane(q)
    N=len(vec);assert N==q*q+q+1
    perms=[[1<<image(*f,p) for p in range(N)] for f in itertools.permutations(range(4))]
    covered=set()
    records={}
    pgl= (q**3-1)*(q**3-q)*(q**3-q*q)//(q-1)
    projective=0;total=0
    for new in itertools.combinations(range(4,N),6):
        mask=15+sum(1<<p for p in new)
        if mask in covered:continue
        pts=(0,1,2,3)+new
        orbit=set();frames=0
        for a,b,c,d in itertools.combinations(pts,4):
            if not (D[a][b][c] and D[a][b][d] and D[a][c][d] and D[b][c][d]):continue
            outside=[image(a,b,c,d,p) for p in pts if p not in (a,b,c,d)]
            for perm in perms:
                orbit.add(15+sum(perm[p] for p in outside))
            frames+=24
        assert mask in orbit and not (orbit&covered)
        covered.update(orbit)
        card,rem=divmod(len(orbit)*pgl,frames)
        assert not rem
        projective+=1;total+=card
        zero=[(a,b,c) for a,b,c in T if not D[pts[a]][pts[b]][pts[c]]]
        G=graph(zero);hits=[]
        for i,edges in cat[signature(zero)]:
            it=nx.algorithms.isomorphism.GraphMatcher(G,graph(edges),node_match=lambda a,b:a==b).isomorphisms_iter()
            perm=next(it,None)
            if perm is not None:hits.append((i,perm,edges))
        assert len(hits)==1
        idx,m,edges=hits[0]
        ambient=[0]*10
        for i,p in enumerate(pts):ambient[m[i]]=p
        assert set(edges)=={t for t in T if not D[ambient[t[0]]][ambient[t[1]]][ambient[t[2]]]}
        rec=records.setdefault(idx,dict(index=idx,points=[vec[p] for p in ambient],pgl_orbits=0,subsets=0))
        rec['pgl_orbits']+=1;rec['subsets']+=card
    assert len(covered)==comb(N-4,6) and total==comb(N,10)
    return dict(order=q,normalized_subsets=len(covered),all_subsets=total,pgl_orbits=projective,matroids=len(records),records=sorted(records.values(),key=lambda r:r['index']))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('catalogue',type=Path);a.add_argument('output',type=Path)
    opt=a.parse_args();cat=catalogue(opt.catalogue)
    result=[]
    for q in (3,4,5):
        row=classify(q,cat);result.append(row);print({k:v for k,v in row.items() if k!='records'},flush=True)
    opt.output.write_bytes((json.dumps(result,separators=(',',':'))+'\n').encode())
