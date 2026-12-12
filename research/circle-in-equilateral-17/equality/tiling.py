"""Exact planar subdivision and clearance checks for the movable point of A.

Lengths in the code are doubled. Each scalar is m+n sqrt(3), with m,n integers.
This calculation needs no optimizer and no copy of the global certificate.
"""
from collections import Counter
import json

Z=(0,0)
def neg(p):return (-p[0],-p[1])
def add(p,q):return (p[0]+q[0],p[1]+q[1])
def sub(p,q):return add(p,neg(q))
def mul(p,q):
    a,b=p
    c,d=q
    return (a*c+3*b*d,a*d+b*c)
def sq(p):return mul(p,p)
def pos(p):
    a,b=p
    if a==0:return b>0
    if b==0:return a>0
    if a>0:return b>0 or a*a>3*b*b
    return b>0 and 3*b*b>a*a
def need(test,*args):
    if not test:raise ValueError(args)
def det(u,v,w):
    a,b=[sub(i,j) for i,j in zip(v,u)]
    c,d=[sub(i,j) for i,j in zip(w,u)]
    return sub(mul(a,d),mul(b,c))
def dist(u,v):return add(*(sq(sub(x,y))for x,y in zip(u,v)))
def mirror(u):return neg(u[0]),u[1]
def edges(poly):return zip(poly,poly[1:]+poly[:1])

# A letter denotes a site on the right or on the symmetry axis.
# In the diagram, the lowercase letter denotes its reflection.
D=((1,1),Z)
E=((3,1),Z)
F=((2,1),(0,1))
G=((0,1),(0,1))
H=(Z,(1,1))
I=((1,1),(0,2))
J=((1,0),(1,2))
K=((1,0),(3,2))
O=(Z,(3,3))
d,e,f,g,i,j,k=map(mirror,(D,E,F,G,I,J,K))
POINTS=(D,E,F,G,H,I,J,K,O,d,e,f,g,i,j,k)
BOARD=(e,E,O)
OUTLINE=[e,d,D,E,F,I,K,O,k,i,f]
TRAPEZOID=[d,D,G,g]
RIGHT=[[E,F,D],[D,F,G],[F,I,G],[I,J,H,G],[I,K,J]]
MIDDLE=[[g,G,H],[H,J,j],[j,J,K,k],[k,K,O]]
FACES=RIGHT+[[mirror(p)for p in reversed(face)]for face in RIGHT]+MIDDLE

def check_outline():
    # The boundary chains are increasing subdivisions of the board edges.
    for chain in [OUTLINE[:4],OUTLINE[3:8],OUTLINE[7:]+[e]]:
        start,end=chain[0],chain[-1]
        previous=None
        for p in chain:
            need(det(start,end,p)==Z,'not on side')
            t=dist(start,p)
            if previous is not None:need(pos(sub(t,previous)),'out of order')
            previous=t
    need(len(set(POINTS))==16 and set(OUTLINE)<=set(POINTS),'point set')
    need(len({p for face in FACES for p in face})==16,'missing vertex')
    for p in POINTS:
        for u,v in edges(list(BOARD)):
            need(not pos(det(v,u,p)),'outside board')

def check_faces():
    checks=Counter()
    edgecount=Counter()
    for face in FACES+[TRAPEZOID]:
        need(set(face)<=set(POINTS) and len(set(face))==len(face),'face vertices')
        for u,v in edges(face):
            for p in face:
                if p not in (u,v):need(pos(det(u,v,p)),'face orientation')
            edgecount[u,v]+=1
        if face==TRAPEZOID:continue
        if len(face)==3:
            need(any(all(dist(p,q)==(4,0)for q in face if q!=p)for p in face),'triangle')
            checks['triangles']+=1
        else:
            need(len(face)==4 and all(dist(u,v)==(4,0)for u,v in edges(face)),'square side')
            need(dist(face[0],face[2])==dist(face[1],face[3])==(8,0),'square diagonal')
            checks['squares']+=1
    # Cancellation of oriented edges gives the sum of winding numbers.
    boundary=Counter(edges(OUTLINE))
    for u,v in set(edgecount)|set(boundary):
        need(edgecount[u,v]-edgecount[v,u]==boundary[u,v]-boundary[v,u],'edge',u,v)
        need(edgecount[u,v]==1,'repeated edge')
    need(checks==dict(triangles=11,squares=3),'face count')
    checks['internal_edges']=(len(edgecount)-len(OUTLINE))//2
    return dict(checks)

def check_arc_endpoints():
    corner=((-1,1),Z)
    peak=(Z,(-1,1))
    for p,tight in [(corner,{D,G}),(peak,{g,G,H}),(mirror(corner),{d,g})]:
        contacts=set()
        for other in POINTS:
            v=sub(dist(p,other),(4,0))
            need(not pos(neg(v)),'collision')
            if v==Z:contacts.add(other)
        need(contacts==tight,'extra contacts')
        need(all(not pos(det(v,u,p))for u,v in edges(list(BOARD))),'arc endpoint outside')
    # The triangle with vertices ±(b−1,0), (0,b−1) is tight at all corners.
    # Check the distance argument for the right wing outside |x| <= h.
    need(dist(D,G)==(4,0) and dist(D,(G[0],Z))==(1,0),'wing')
    # The remaining sites have height >= b, or |x| >= b.
    for x,y in set(POINTS)-{g,G}:
        need(not pos(sub(H[1],y)) or not pos(sub(D[0],x)) or not pos(sub(D[0],neg(x))),
             'missing guard for central rectangle')
    return [2,3,2]

def run():
    check_outline()
    return dict(**check_faces(),fixed_sites=len(POINTS),arc_vertex_contacts=check_arc_endpoints())

if __name__=='__main__':print(json.dumps(run(),indent=2))
