"""Classify the GF(7) C# projective orbit representatives in the MMIB catalogue."""
import argparse,itertools,json,math
from pathlib import Path
import networkx as nx
from replay import T,plane,graph,signature,catalogue
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('catalogue',type=Path);p.add_argument('orbits',type=Path);p.add_argument('output',type=Path)
a=p.parse_args()
cat=catalogue(a.catalogue)
graphs={i:graph(edges) for group in cat.values() for i,edges in group}
vec,D,image=plane(7)
records={}
total=normalized=0;seen=set()
for line in a.orbits.read_text().splitlines():
    *pts,size,frames,card=map(int,line.split())
    assert len(pts)==10 and sorted(set(pts))==pts and tuple(pts) not in seen
    seen.add(tuple(pts));assert size*5630688==frames*card
    zero=[(a,b,c) for a,b,c in T if not D[pts[a]][pts[b]][pts[c]]]
    G=graph(zero);hits=[]
    for i,edges in cat[signature(zero)]:
        m=next(nx.algorithms.isomorphism.GraphMatcher(G,graphs[i],node_match=lambda a,b:a==b).isomorphisms_iter(),None)
        if m is not None:hits.append((i,m,edges))
    assert len(hits)==1
    idx,perm,expected=hits[0];ambient=[0]*10
    for j in range(10):ambient[perm[j]]=pts[j]
    assert set(expected)=={t for t in T if not D[ambient[t[0]]][ambient[t[1]]][ambient[t[2]]]}
    rec=records.setdefault(idx,dict(index=idx,points=[vec[v] for v in ambient],pgl_orbits=0,subsets=0))
    rec['pgl_orbits']+=1;rec['subsets']+=card
    normalized+=size;total+=card
assert normalized==math.comb(53,6) and total==math.comb(57,10)
out=dict(order=7,normalized_subsets=normalized,all_subsets=total,pgl_orbits=len(seen),matroids=len(records),records=sorted(records.values(),key=lambda r:r['index']))
a.output.write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())
print({k:v for k,v in out.items() if k!='records'})
