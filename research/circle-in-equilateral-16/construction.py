"""Verify the common side and the two 15-site frames in exact arithmetic."""
from fractions import Fraction
from itertools import combinations, permutations
from math import isqrt
import json


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


DEN = 1 << 256


class I:
    """Closed intervals with denominator DEN. All operations round outward."""
    def __init__(self, lo, hi):
        require(lo <= hi, "reversed interval")
        self.lo, self.hi = lo, hi

    @staticmethod
    def lift(x):
        if isinstance(x,I):
            return x
        q = Fraction(x)*DEN
        return I(q.numerator//q.denominator, -((-q.numerator)//q.denominator))

    def __add__(self, other):
        y = I.lift(other)
        return I(self.lo+y.lo,self.hi+y.hi)

    __radd__=__add__

    def __neg__(self):
        return I(-self.hi,-self.lo)

    def __sub__(self, other):
        return self + (-I.lift(other))

    def __rsub__(self, other):
        return I.lift(other) + (-self)

    def __mul__(self, other):
        y=I.lift(other)
        p=[a*b for a in (self.lo,self.hi) for b in (y.lo,y.hi)]
        return I(min(p)//DEN,-((-max(p))//DEN))

    __rmul__=__mul__

    def __truediv__(self, other):
        y=I.lift(other)
        require(y.lo>0,"denominator not strictly positive")
        return self * I(DEN**2//y.hi,-((-DEN**2)//y.lo))

    def __rtruediv__(self, other):
        return I.lift(other)/self

    def sqrt(self):
        require(self.lo>0,"square-root branch not strictly positive")
        return I(isqrt(self.lo*DEN),isqrt(self.hi*DEN)+1)

    def square(self):
        m=0 if self.lo<=0<=self.hi else min(abs(self.lo),abs(self.hi))
        n=max(abs(self.lo),abs(self.hi))
        return I(m*m//DEN,-((-n*n)//DEN))

    def nearest(self):
        a,b=((2*z+DEN)//(2*DEN) for z in (self.lo,self.hi))
        require(a==b and (2*a-1)*DEN<2*self.lo
                and 2*self.hi<(2*a+1)*DEN, "unresolved rounding")
        return a


from fractions import Fraction as F

# Affine forms on the basis 1, r, t, b, u.
class Form:
    def __init__(self,x=0):
        self.v=x if type(x)==tuple else (F(x),F(0),F(0),F(0),F(0))
    def __add__(self,x):
        return Form(tuple(a+b for a,b in zip(self.v,form(x).v)))
    __radd__=__add__
    def __neg__(self):
        return Form(tuple(-x for x in self.v))
    def __sub__(self,x):
        return self+(-form(x))
    def __rsub__(self,x):
        return form(x)+(-self)
    def __mul__(self,x):
        return Form(tuple(v*x for v in self.v))
    __rmul__=__mul__
    def __truediv__(self,x):
        return self*F(1,x)
    def interval(self,w):
        return sum((c*y for c,y in zip(self.v,w)),I.lift(0))

def form(x):return x if isinstance(x,Form) else Form(x)

r,t,b,u=[Form(tuple(F(i==j) for i in range(5))) for j in range(1,5)]
L=3+2*r+t
a=2+r-t
P=((2*a-b)/3,(2*b-a)/3)
Z=(u,(L-1+b-u)/2)
W=(2-t,1+r+t)
COMMON=[(0,0),(L,0),(0,L),P,(a,0),(0,b),Z,(0,L-1),(1,L-1),(2,L-2),W]
FRAMES=[COMMON+[(2+r,r),(2+r,1+r),(L-1,0),(L-1,1)],
        COMMON+[(a+1,0),(3+r,r),(3,L-3),(3-t,r+t)]]
FREE=(F(119,100),F(119,100))


def metric(x,y):
    # Coefficients of x² + xy + y² - 1 in an upper triangular matrix.
    x,y=form(x).v,form(y).v
    p=[[F(0)]*5 for _ in range(5)]
    p[0][0]=-1
    for i in range(5):
        for j in range(5):
            p[min(i,j)][max(i,j)]+=x[i]*x[j]+x[i]*y[j]+y[i]*y[j]
    return p


# Three defining quadratics, eliminated in descending variable order.
# Q(P)=1 is equivalent to a² - ab + b² = 3.
# Q(Z-(0,b))=1 is equivalent to 3u² + (L-1-b)² = 4.
RULES=[metric(u,Z[1]-b),metric(*P),metric(r,t)]


def identity(dx,dy):
    q=metric(dx,dy)
    for k,p in zip([4,3,2],RULES):
        h=q[k][k]/p[k][k]
        q=[[x-h*y for x,y in zip(row,rule)] for row,rule in zip(q,p)]
    return all(not any(row) for row in q)


def basis(rad):
    s=((4-3*rad.square()).sqrt()-rad)/2
    ax=2+rad-s
    bx=(ax+(12-3*ax.square()).sqrt())/2
    side=3+2*rad+s
    ux=((4-(side-1-bx).square())/3).sqrt()
    return [I.lift(1),rad,s,bx,ux]


def error(dx,dy,w):
    x,y=dx.interval(w),dy.interval(w)
    return x.square()+x*y+y.square()-1


def sign(x):
    w=basis(I.lift(x))
    v=error(Z[0]-W[0],Z[1]-W[1],w)
    require(v.lo>0 or v.hi<0,'inconclusive closure')
    return v.lo>0


def bracket():
    lo,hi=F("0.475713888265004"),F("0.475713888265006")
    basis(I(I.lift(lo).lo,I.lift(hi).hi))
    require(not sign(lo) and sign(hi),'no sign change')
    for _ in range(165):
        m=(lo+hi)/2
        if sign(m): hi=m
        else:lo=m
    require(not sign(lo) and sign(hi),'lost bracket')
    return lo,hi


def verify(R=65536,scale=10**8):
    S=5*R
    lo,hi=bracket()
    w=basis(I(I.lift(lo).lo,I.lift(hi).hi))
    side=L.interval(w)
    require(side.lo>2*DEN and side.hi<5*DEN,'side')
    cells=[(i,j,m-i-j) for m in (4,3) for i in range(m+1) for j in range(m+1-i)]
    output=[]
    for frame in FRAMES:
        walls={};triples={};pts={}
        for i,(x,y) in enumerate(frame+[FREE]):
            vals=(form(x),form(y),L-x-y)
            pts[i]=vals
            ws=[k for k,p in enumerate(vals) if not any(p.v)]
            xyz=[p.interval(w) for p in vals]
            require(all(z.lo>0 for k,z in enumerate(xyz) if k not in ws),'wall')
            if i<15:
                walls[i]=ws
                triples[i]=xyz
            else:
                require(not ws,'free site on wall')
        contacts=[]
        for i,j in combinations(range(16),2):
            dx,dy,dz=(f-g for f,g in zip(pts[i],pts[j]))
            value=error(dx,dy,w)
            if identity(dx,dy) or (i,j)==(6,10):
                require(j<15 and value.lo<=0<=value.hi,('contact',i,j))
                contacts.append([i,j,[(scale*q.interval(w)).nearest() for q in (dx,dy,dz)]])
            else:
                require(value.lo>0,('noncontact',i,j))
        require(len(contacts)==20 and sum(map(len,walls.values()))==13,'incidence counts')
        maps=[]
        for perm in permutations(range(3)):
            slots={}
            for i,coords in triples.items():
                z=[I.lift(0 if k in walls[i] else S) if i<3 else S*coords[k]/side for k in perm]
                options=[n for n,c in enumerate(cells)
                         if all(v*R*DEN<=q.lo and q.hi<=(v+1)*R*DEN for v,q in zip(c,z))]
                require(len(options)==1 and options[0] not in slots,('cell',i,perm))
                slots[options[0]]=[i,[q.nearest() for q in z]]
            maps.append(dict(permutation=perm,cells=slots))
        output.append(dict(center_triangle_side_interval=[str(F(z,DEN)) for z in (side.lo,side.hi)],
                    wall_axes=walls,reference_shapes=maps,contacts=contacts,grid_sum=S,
                    contact_scale=scale,pairs_checked=120,parameter=[str(lo),str(hi)]))
    return output


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
