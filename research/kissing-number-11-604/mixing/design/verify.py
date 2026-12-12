"""Classify full four-fiber support designs. All searches are on finite bit masks."""
from itertools import combinations, permutations,product
from collections import Counter
import json
V=range(8)
pairs=[(0,1),(2,3),(4,5),(6,7)]
cross=sorted({tuple(sorted(x)) for p,q in combinations(pairs,2) for x in product(p,q)})
triples=sorted({tuple(sorted(x)) for p,q,r in combinations(pairs,3) for x in product(p,q,r)})
cover=[sum(1<<cross.index(e) for e in combinations(t,2)) for t in triples]
def solve(todo,chosen=0):
 if not todo:
  yield chosen;return
 e=todo&-todo
 for i,m in enumerate(cover):
  if e&m and todo&m==m:yield from solve(todo^m,chosen|1<<i)
layers=sorted(solve((1<<24)-1))
options=[q for q in permutations(layers,3) if not any(a&b for a,b in combinations(q,2))]
assert len(layers)==8 and len(options)==48
def images():
 for g in permutations(range(4)):
  for flips in product(range(2),repeat=4):
   p=[2*g[i//2]+((i%2)^flips[i//2]) for i in V]
   tr=[triples.index(tuple(sorted(p[v] for v in t))) for t in triples]
   yield {m:sum(1<<tr[i] for i in range(len(triples)) if m>>i&1) for m in layers}
automorphisms=list(images());remaining=set(options);orbits=[]
while remaining:
 s=min(remaining);orbit={tuple(g[x] for x in s) for g in automorphisms}
 assert orbit<=remaining;remaining-=orbit;orbits.append(len(orbit))
print({'fullLayers':len(layers),'orderedDesigns':len(options),'headRelabelingOrbits':orbits})

# Allow separate layer choices for the negative and positive tail signs.
# Pairwise disjointness between layers means the three sets of choices
# occupy disjoint nonempty subsets of one four-clique of the layer graph.
neighbors={a:{b for b in layers if not a&b} for a in layers}
assert all(len(S)==3 and all(not x&y for x,y in combinations(S,2)) for S in neighbors.values())
families=[tuple(zip(a,b)) for a in options for b in options
          if all(not x&y for i,x in enumerate(a) for j,y in enumerate(b) if i!=j)]
assert len(families)==192
frame=((1,2,2),(2,-2,1),(2,1,-2)) # actual Station common frame on coordinates 1,6,8
def canon(v):return min(tuple(v),tuple(-a for a in v))
tail_maps=[]
for dest in permutations(range(3)):
 for sig in product((-1,1),repeat=3):
  def image(u):
   out=[0]*3
   for j in range(3):out[dest[j]]=sig[j]*u[j]
   return canon(out)
  if {image(u) for u in frame}=={canon(u) for u in frame}:tail_maps.append((dest,sig))
def move(assignment,head,tail):
 dest,signs=tail;nexts=[None]*3
 for i,(l,r) in enumerate(assignment):
  nexts[dest[i]]=(head[l],head[r]) if signs[i]==1 else (head[r],head[l])
 return tuple(nexts)
remaining=set(families);geometric=[]
while remaining:
 s=min(remaining);O={move(s,g,t) for g in automorphisms for t in tail_maps}
 assert O<=remaining;remaining-=O;geometric.append(O)
assert sorted(map(len,geometric))==[48,144]
print({'allSignAssignments':len(families),'headTailOrbits':sorted(map(len,geometric)),'tailFrameSymmetries':len(tail_maps)})

# Convert the two Station-based configurations to this eight-head, three-tail
# labeling, reconstruct all signed integer orbits from each phase assignment,
# and match the original rows. This step uses only the standard library.
from ast import literal_eval
import hashlib,struct,zipfile,sys
from pathlib import Path
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'station.npz'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='61b3a572ad194a3b97d8bcae8694d57ae676328a81ef0e4db95e57a2c9d44f37'
with zipfile.ZipFile(src) as z:blob=z.read('config_coefficients.npy')
length=int.from_bytes(blob[8:10],'little');spec=literal_eval(blob[10:10+length].decode().strip())
assert spec=={'descr':'<i2','fortran_order':False,'shape':(3,604,11,2)}
v=struct.unpack('<'+str(3*604*22)+'h',blob[10+length:])
order=[0,3,2,7,4,10,5,9,1,6,8]
records=[]
for n in range(3):
 rec=[]
 for i in range(604):
  k=22*(604*n+i)
  rec.append(tuple((v[k+2*j],v[k+2*j+1]) for j in order))
 records.append(rec)
def pure_row(head=(),tail=(0,0,0)):
 row=[(0,0)]*8+[(0,2*q) for q in tail]
 for i,value in head:row[i]=(value,0)
 return tuple(row)
E=set()
for pair in pairs:
 for u in frame:
  for a,b,c in product((-1,1),repeat=3):
   E.add(pure_row(zip(pair,(6*a,6*b)),[c*q for q in u]))
for u,vv in combinations(frame,2):
 for a,b in product((-1,1),repeat=2):E.add(pure_row(tail=[a*x+b*y for x,y in zip(u,vv)]))
assert len(E)==108 and E==set(records[0][496:])
def mask_support(s):
 return [(i,x//6) for i,(x,y) in enumerate(s) if x]
def make(assignment):
 core={pure_row([(i,12*s)]) for i in V for s in (-1,1)}
 for I,J in combinations(pairs,2):
  for signs in product((-6,6),repeat=4):core.add(pure_row(zip(I+J,signs)))
 for j,(minus,plus) in enumerate(assignment):
  for es,l in [(-1,minus),(1,plus)]:
   for idx,T in enumerate(triples):
    if l>>idx&1:
     for signs in product((-6,6),repeat=3):core.add(pure_row([*zip(T,signs),(8+j,6*es)]))
 assert len(core)==496
 return core
reps=[set(records[i][:496]) for i in (0,2)]
matches=[None,None]
for oi,O in enumerate(geometric):
 for s in O:
  c=make(s)
  for j,r in enumerate(reps):
   if c==r:matches[j]=len(O)
assert matches==[48,144]
for i,r in enumerate(reps):
 combined=r|E
 antipodes=sum(tuple((-a,-b) for a,b in x) in combined for x in combined)//2
 assert antipodes==(302,238)[i]
print({'matchingStationCoreIndices':[1,3],'orbitSizes':matches,'antipodalPairCounts':[302,238],
       'maximaByNumberOfDesignatedPairs':[508+24*m for m in range(5)]})

