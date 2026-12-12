"""Independent exact tied constructions for sixteenth-disk frames A and B.

The parameter is g=L-3. Three positive square roots construct all sites.
Algebraic identities independent of the final closure are verified by
polynomial reduction; the remaining unit distance follows by continuity.
A 16th site is verified strictly feasible and omitted from both local cores.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from math import isqrt
import json


def need(test, detail):
    if not test:
        raise ValueError(detail)


K=1<<240


class Interval:
    """Closed intervals, both endpoints in units of 1/K."""
    def __init__(self,l,h):
        need(l<=h,"empty interval")
        self.l,self.h=l,h

    @staticmethod
    def of(x):
        if isinstance(x,Interval):
            return x
        x=F(x)*K
        return Interval(x.__floor__(),x.__ceil__())

    def __add__(self,q):
        q=self.of(q)
        return Interval(self.l+q.l,self.h+q.h)

    __radd__=__add__

    def __neg__(self):
        return Interval(-self.h,-self.l)

    def __sub__(self,q):
        return self+(-self.of(q))

    def __rsub__(self,q):
        return self.of(q)+(-self)

    def __mul__(self,q):
        q=self.of(q)
        z=[x*y for x in (self.l,self.h) for y in (q.l,q.h)]
        return Interval(min(z)//K,-((-max(z))//K))

    __rmul__=__mul__

    def __truediv__(self,q):
        q=self.of(q)
        need(q.l>0,"denominator not positive")
        return self*Interval(K*K//q.h,-((-K*K)//q.l))

    def sqrt(self):
        need(self.l>0,"nonpositive radical branch")
        return Interval(isqrt(K*self.l),isqrt(K*self.h)+1)

    def rounded(self):
        k=(2*self.l+K)//(2*K)
        need((2*k-1)*K<2*self.l and 2*self.h<(2*k+1)*K,"uncertain rounding")
        return k


ZERO=(0,0,0,0)


class Poly:
    """Sparse rational polynomials in g,e,y,z; only degree two is needed."""
    def __init__(self,data):
        self.data={m:F(v) for m,v in data.items() if v}

    @staticmethod
    def of(x):
        return x if isinstance(x,Poly) else Poly({ZERO:x})

    def __add__(self,x):
        d=self.data.copy()
        for m,v in self.of(x).data.items():
            d[m]=d.get(m,0)+v
        return Poly(d)

    __radd__=__add__

    def __neg__(self):
        return Poly({m:-v for m,v in self.data.items()})

    def __sub__(self,x):
        return self+(-self.of(x))

    def __rsub__(self,x):
        return self.of(x)+(-self)

    def __mul__(self,x):
        d={}
        for m,v in self.data.items():
            for n,w in self.of(x).data.items():
                k=tuple(a+b for a,b in zip(m,n))
                d[k]=d.get(k,0)+v*w
        return Poly(d)

    __rmul__=__mul__

    def __truediv__(self,x):
        return self*F(1,x)


def var(k,power=1):
    return tuple(power if j==k else 0 for j in range(4))


def construct(g,root):
    L=g+3
    # In frame A the shared unit neighbor of (L-1,0) and (2,L-3)
    # is (2+r,r) on their perpendicular bisector x-y=2. Solving its
    # first contact equation gives 2r=g-e, with the smaller root selected.
    e=root((4-g*g)/3)
    r=(g-e)/2
    # p and L-1 are the two x-axis intersections of its unit circle.
    p=5+3*r-L
    # The common unit neighbor of (0,0) and (p,0) is P=(x,y).
    # Its other intersection with the y-axis is (0,b).
    y=root((4-p*p)/3)
    x=(p-y)/2
    b=x+2*y
    gap=L-1-b
    z=root((4-gap*gap)/3)
    shared=[(0,0),(L,0),(0,L),(x,y),(p,0),(0,b),
            (z,(L-1+b-z)/2),(0,L-1),(1,L-1),(2,L-2),
            (5+2*r-L,L-2-r)]
    A=shared+[(2+r,r),(2+r,1+r),(L-1,0),(L-1,1)]
    # Replace four sites by two translated pairs, retaining the shared core.
    B=shared+[(p+1,0),(3+r,r),(3,L-3),(shared[10][0]+1,shared[10][1]-1)]
    return L,(A,B)


def norm(p,q):
    u,v=p[0]-q[0],p[1]-q[1]
    return u*u+u*v+v*v


COMMON={(0,3),(3,4),(3,5),(5,6),(6,7),(6,10),(7,8),(2,7),(2,8),(8,9),(9,10)}
PAIRS=[COMMON|{(4,11),(11,13),(11,12),(1,13),(13,14),(1,14),(12,14),(10,12),(9,12)},
       COMMON|{(4,11),(10,14),(12,14),(11,14),(13,14),(9,13),(11,12),(12,13),(1,12)}]
CLOSURE=(6,10)


def algebraic_audit():
    roots=[]
    def radical(p):
        roots.append(p)
        return Poly({var(len(roots)):1})
    L,frames=construct(Poly({var(0):1}),radical)
    need(len(roots)==3,"unexpected tower")
    def reduce(p):
        # Every coordinate is affine, every tested expression quadratic.
        # Substitute z², then y², then e² using their defining equations.
        p=Poly.of(p)
        need(all(sum(m)<=2 for m in p.data),"unexpected polynomial degree")
        for k,rhs in reversed(list(enumerate(roots,1))):
            square=var(k,2)
            v=p.data.get(square,0)
            p=p-v*Poly({square:1})+v*rhs
        return p.data
    for frame,edges in zip(frames,PAIRS):
        need(len(edges)==20,"expected 20 bonds")
        for i,j in edges-{CLOSURE}:
            need(not reduce(norm(frame[i],frame[j])-1),("false symbolic contact",i,j))
    return L,frames,reduce


def isolate():
    lo,hi=F("4.62476")-3,F("4.62477")-3
    def at(g):
        _,(a,_)=construct(g,Interval.sqrt)
        return norm(a[6],a[10])-1
    def sign(x):
        need(x.l>0 or x.h<0,"unresolved closure sign")
        return 1 if x.l>0 else -1
    at(Interval(Interval.of(lo).l,Interval.of(hi).h))
    direction=sign(at(Interval.of(lo)))
    need(sign(at(Interval.of(hi)))==-direction,"no sign change")
    for _ in range(65):
        m=(lo+hi)/2
        if sign(at(Interval.of(m)))==direction:
            lo=m
        else:
            hi=m
    return lo,hi


def verify(R=65536,scale=10**8):
    need(type(R) is int and R>0 and type(scale) is int and scale>0,"invalid scale")
    SL,symbolic,reduce=algebraic_audit()
    lo,hi=isolate()
    L,frames=construct(Interval(Interval.of(lo).l,Interval.of(hi).h),Interval.sqrt)
    S=5*R
    cells=[(i,j,m-i-j) for m in (4,3) for i in range(m+1) for j in range(m-i+1)]
    outputs=[]
    for f,(points,exact) in enumerate(zip(frames,symbolic)):
        contacts=[]
        walls={}
        bary=[]
        for i,(u,v) in enumerate(points):
            w=list(map(Interval.of,(u,v,L-u-v)))
            su,sv=exact[i]
            faces=(su,sv,SL-su-sv)
            walls[i]=[]
            for t,face in enumerate(faces):
                if not reduce(face):
                    need(w[t].l<=0<=w[t].h,"wall identity disagreement")
                    walls[i].append(t)
                else:
                    need(w[t].l>0,("unexpected wall violation",f,i,t))
            bary.append(w)
        expected=[{0,2,5,7},{0,1,4,13 if f==0 else 11},{1,2,8,9,14 if f==0 else 13}]
        need(all({i for i in walls if t in walls[i]}==s for t,s in enumerate(expected)),"wrong walls")
        for i,j in combinations(range(15),2):
            h=Interval.of(norm(points[i],points[j])-1)
            if (i,j) in PAIRS[f]:
                need(h.l<=0<=h.h,("contact enclosure",f,i,j))
                contacts.append([i,j,[(scale*(a-b)).rounded() for a,b in zip(bary[i],bary[j])]])
            else:
                need(h.l>0,("overlap or unexpected bond",f,i,j))
        free=(F(119,100),F(119,100))
        need((L-sum(free)).l>0,"rattler outside")
        for i,p in enumerate(points):
            need(Interval.of(norm(p,free)-1).l>0,("rattler not strict",f,i))
        grid=[]
        for perm in permutations(range(3)):
            ref={}
            for i,w in enumerate(bary):
                zz=[Interval.of(0) if t in walls[i] else Interval.of(S) if len(walls[i])==2
                    else S*w[t]/L for t in perm]
                slots=[k for k,c in enumerate(cells) if all(
                    n*R*K<=z.l and z.h<=(n+1)*R*K for n,z in zip(c,zz))]
                need(len(slots)==1 and slots[0] not in ref,("ambiguous slot",f,i,perm,slots))
                ref[slots[0]]=[i,[z.rounded() for z in zz]]
            grid.append(dict(permutation=perm,cells=ref))
        outputs.append(dict(center_triangle_side_interval=[str(lo+3),str(hi+3)],contacts=contacts,
                            wall_axes=walls,reference_shapes=grid,pairs_checked=120,grid_sum=S,
                            contact_scale=scale))
    return outputs


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
