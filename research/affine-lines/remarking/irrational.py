"""FMM's irrational parent, computed using exact incidence over Q(sqrt(5))."""
from collections import Counter
import itertools,sys
from pathlib import Path
p=Path(__file__).parent
def counts(module_dir=None):
    if module_dir is None:
        from perles_field import ROWS,normalized_cross as cross
    else:
        sys.path.insert(0,str(module_dir))
        from perles import ROWS,normalized_cross as cross
    pts=list(zip(*ROWS));pairs=[(a,b) for b in range(1,9) for a in range(b)]
    join={}
    for i,(a,b) in enumerate(pairs):
        q=cross(pts[a],pts[b]);join[q]=join.get(q,0)|(1<<i)
    vertices={}
    for l,m in itertools.combinations(join,2):
        v=cross(l,m);vertices[v]=vertices.get(v,0)|join[l]|join[m]
    old=set()
    for i in range(9):
        j=next(x for x in range(9) if x!=i)
        a=cross(pts[i],pts[j])
        b=next(cross(pts[i],pts[k]) for k in range(9) if k!=i and cross(pts[i],pts[k])!=a)
        old.add(cross(a,b))
    edges={masked:sum(v&masked==masked for v in vertices.values()) for masked in join.values()}
    faces=1+sum(edges.values())-len(vertices)
    result=Counter({0:faces})
    result.update(edges)
    result.update(mask for vertex,mask in vertices.items() if vertex not in old)
    assert (len(old),len(vertices),sum(edges.values()),faces,sum(result.values()))==(9,42,107,66,206)
    return result
if __name__=='__main__':print(sorted(counts().items()))
