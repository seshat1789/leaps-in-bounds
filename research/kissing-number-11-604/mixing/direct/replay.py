"""Verify the finite 11D Station mixing result using only the Python standard library."""
from ast import literal_eval
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys
import zipfile

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'station.npz'
assert hashlib.sha256(DATA.read_bytes()).hexdigest() == '61b3a572ad194a3b97d8bcae8694d57ae676328a81ef0e4db95e57a2c9d44f37'

def npy(archive, name, shape, dtype, code):
    data = archive.read(name+'.npy')
    assert data[:8] == b'\x93NUMPY\x01\x00'
    size = int.from_bytes(data[8:10], 'little')
    header = literal_eval(data[10:10+size].decode('ascii').strip())
    assert header == {'descr':dtype, 'fortran_order':False, 'shape':shape}
    values = data[10+size:]
    count=1
    for v in shape: count*=v
    return struct.unpack('<'+str(count)+code,values)

with zipfile.ZipFile(DATA) as archive:
    assert npy(archive,'config_denominator',(),'<i2','h')==(6,)
    assert npy(archive,'core_size',(),'<i2','h')==(496,)
    data=npy(archive,'config_coefficients',(3,604,11,2),'<i2','h')
    signs=npy(archive,'shell_582',(582,11),'|i1','b')

records=[[data[k:k+22] for k in range(i*604*22,(i+1)*604*22,22)] for i in range(3)]
sets=[set(v) for v in records]
negative=lambda v:tuple(-x for x in v)
record_union=set.union(*sets)
closed=record_union|{negative(v) for v in record_union}
classical={tuple(a for c in signs[k:k+11] for a in (6*c,0)) for k in range(0,len(signs),11)}
assert len(classical)==582 and {negative(v) for v in classical}==classical
rows=sorted(closed|classical)
index={v:i for i,v in enumerate(rows)}
pool={index[r] for r in closed}
record_ids=[{index[r] for r in S} for S in sets]
assert len(record_union)==776 and len(closed)==840 and len(rows)==1332
core3=set(records[2][:496])
mother=core3|{negative(v) for v in core3}
assert len(mother)==624 and mother<=closed
for S in sets: assert len(S)==604

def positive(a,b):
    if b==0:return a>0
    if a==0:return b>0
    if a>0 and b>0:return True
    if a<0 and b<0:return False
    return a*a>2*b*b if a>0 else 2*b*b>a*a

adj=[set() for _ in rows]
for i,r in enumerate(rows):
    terms=[(k,r[k],r[k+1]) for k in range(0,22,2) if r[k] or r[k+1]]
    for j in range(i+1):
        a,b=0,0
        v=rows[j]
        for k,p,q in terms:
            a+=p*v[k]+2*q*v[k+1]
            b+=p*v[k+1]+q*v[k]
        if i==j:assert (a,b)==(144,0)
        elif positive(a-72,b):
            adj[i].add(j)
            adj[j].add(i)
for S in record_ids:assert all(not (adj[i]&S) for i in S)
assert sum(len(adj[v]&pool) for v in pool)==2*1410
assert sum(map(len,adj))==2*7270

# The sorted vertex ordering above is the numbering in the clique certificate.
cliques=[set(c) for c in json.loads((HERE/'cliques-1332.json').read_text())]
assert len(cliques)==604 and sum(map(len,cliques))==1332
assert set.union(*cliques)==set(range(1332))
for c in cliques:
    for v in c:assert c-{v}<=adj[v]
owner={v:i for i,c in enumerate(cliques) for v in c}

# An optimum must choose a member of every clique. If a candidate sees all
# still admissible members of another clique, it cannot occur in an optimum.
def propagate(domains, todo):
    todo=list(todo);queued=set(todo)
    while todo:
        i=todo.pop();queued.remove(i)
        if not domains[i]:return False
        for v in set.intersection(*(adj[w] for w in domains[i]))-domains[i]:
            j=owner[v]
            if v not in domains[j]:continue
            domains[j].remove(v)
            if not domains[j]:return False
            if j not in queued:queued.add(j);todo.append(j)
    return True

domains=[c.copy() for c in cliques]
assert propagate(domains,range(604))
outsiders=set.union(*domains)-pool
assert len(outsiders)==17
for v in outsiders:
    trial=[c.copy() for c in domains]
    trial[owner[v]]={v}
    assert not propagate(trial,[owner[v]])

# Opposite classes of each connected component of the original closed union
# are independent. A perfect matching forces any optimum to take one endpoint
# per edge. Each cross edge makes choosing its left endpoint force the left
# endpoint on the matching edge at its right endpoint.
def components(vertices, neighborhood):
    left=set(vertices);out=[]
    while left:
        start=min(left);seen={start};todo=[start];left.remove(start)
        while todo:
            new=neighborhood(todo.pop())&left;left-=new;seen|=new;todo.extend(new)
        out.append(seen)
    return out

graph_components=components(pool,lambda v:adj[v])
isolates=[c for c in graph_components if len(c)==1]
nontrivial=sorted((c for c in graph_components if len(c)>1),key=len)
assert len(isolates)==368 and [len(c) for c in nontrivial]==[128,128,216]
anchor=record_ids[0];side_pairs=[]
for comp in nontrivial:
    A,B=comp&anchor,comp-anchor
    assert len(A)==len(B) and all(not (adj[v]&part) for part in (A,B) for v in part)
    matched={}
    def augment(a,seen):
        for b in sorted(adj[a]&B):
            if b in seen:continue
            seen.add(b)
            if b not in matched or augment(matched[b],seen):matched[b]=a;return True
        return False
    assert all(augment(a,set()) for a in sorted(A))
    assert set(matched)==B and set(matched.values())==A
    arrows={a:{matched[b] for b in adj[a]&B} for a in A}
    seed=min(A)
    for graph in (arrows,{a:{v for v in A if a in arrows[v]} for a in A}):
        seen={seed};todo=[seed]
        while todo:
            new=graph[todo.pop()]-seen;todo.extend(new);seen|=new
        assert seen==A
    side_pairs.append((A,B))
# Exhibit and check all eight side choices directly.
fixed=set.union(*isolates)
winners=[fixed|set.union(*(pair[(mask>>i)&1] for i,pair in enumerate(side_pairs))) for mask in range(8)]
assert all(len(S)==604 and all(not (adj[i]&S) for i in S) for S in winners)
assert len({frozenset(s) for s in winners})==8
assert all(S in winners for S in record_ids)
# The two alternative centrally symmetric mother-shell choices are conjugate
# by a common coordinate permutation fixing either extension. The other
# two mother choices are exchanged by global negation.
permutation=[0,1,7,3,9,10,6,2,8,4,5]
def permute(r):
    v=[0]*22
    for i,j in enumerate(permutation):v[2*j:2*j+2]=r[2*i:2*i+2]
    return tuple(v)
for group in ((0,3),(4,7)):
    a,b=group
    assert {index[permute(rows[i])] for i in winners[a]}==winners[b]
for a,b in ((1,2),(5,6)):
    assert {index[negative(rows[i])] for i in winners[a]}==winners[b]
mixed={index[r] for r in records[2][:496]+records[0][496:]}
assert mixed==winners[2]
def invariants(S):
    pts=[rows[i] for i in sorted(S)]; hist=Counter()
    for i,r in enumerate(pts):
        terms=[(k,r[k],r[k+1]) for k in range(0,22,2) if r[k] or r[k+1]]
        for v in pts[:i]:
            a,b=0,0
            for k,p,q in terms:
                a+=p*v[k]+2*q*v[k+1]
                b+=p*v[k+1]+q*v[k]
            hist[a,b]+=1
    assert sum(hist.values())==182106
    return (hist[72,0],hist[-144,0],len(hist))
representatives=[*record_ids,mixed]
fingerprints=[invariants(s) for s in representatives]
assert fingerprints==[(19704,302,22),(22904,302,14),(22840,238,15),(19640,238,23)]
print(json.dumps({'recordUnion':len(record_union),'withAntipodes':len(closed),'integerCoreParent':len(mother),
    'withShell582':len(rows),'recordConflictEdges':1410,'expandedConflictEdges':7270,
    'recordComponentVertices':[len(c) for c in nontrivial],'isolates':len(isolates),
    'expandedCliqueSizes':dict(sorted(Counter(map(len,cliques)).items())),
    'outsidersAfterPropagation':len(outsiders),'maximum':604,'labelledMaxima':len(winners),'isometryClasses':len(fingerprints),'recordAndMixedInvariants':fingerprints},indent=2))

