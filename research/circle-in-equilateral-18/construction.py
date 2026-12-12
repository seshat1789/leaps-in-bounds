"""t18a, Graham--Lubachevsky Fig. 2.2: an exact existence certificate.

Run python construction.py. verify(R=65536,scale=10**8) returns a JSON-ready
receipt. Printed disk numbers label all coordinates, walls and contact rows.
Repeated rational bisection retains opposite signs, with no assumption that
the scalar closure equation is monotone. All features certified below hold
for a root in the returned bracket; uniqueness outside it is not claimed.
"""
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


def add(p,q):
    return p[0]+q[0],p[1]+q[1]


def sub(p,q):
    return p[0]-q[0],p[1]-q[1]


def times(k,p):
    return k*p[0],k*p[1]


def dot(p,q):
    return p[0]*q[0]+p[1]*q[1]


def sq(p):
    return I.lift(p[0]).square()+I.lift(p[1]).square()


def ccw(v):
    return -v[1],v[0]


def meet(p,q,sign):
    """Midpoint +/- perpendicular offset: both squared distances equal 1."""
    d=sub(q,p)
    k=(1/sq(d)-Fraction(1,4)).sqrt()
    return add(times(Fraction(1,2),add(p,q)),times(sign*k,ccw(d)))


def build(L):
    g=I.lift(3).sqrt()
    h=g/2
    zero=I.lift(0)
    right=(-I.lift(1)/2,h)  # from 6 toward 3
    p={5:(zero,zero),13:(I.lift(1),zero),18:(I.lift(2),zero),
       7:(L-1,zero),6:(L,zero),3:(L/2,L*h)}
    p[16]=(I.lift(Fraction(1,2)),h)
    p[17]=add(p[6],right)
    p[4]=meet(p[18],p[7],+1)
    # Opposite vertex of the rhombus 4,7,17,8.
    p[8]=sub(add(p[4],p[17]),p[7])
    # Reflect 17 through the perpendicular projection of 8 to the right
    # wall. This keeps 14 on the wall and preserves its unit distance to 8.
    r=2*dot(sub(p[8],p[6]),right)-1
    require(r.lo>DEN and (L-r-1).lo>0,"right-wall order")
    p[14]=add(p[6],times(r,right))
    p[10]=add(p[14],right)
    p[9]=meet(p[3],p[10],-1)
    # Two clockwise 60-degree rotations form equilateral triangles.
    def turn(v):
        return add(times(Fraction(1,2),v),times(-h,ccw(v)))
    v=turn(sub(p[10],p[9]))
    p[12]=add(p[9],v)
    p[11]=add(p[9],turn(v))
    # 11 also lies on the left wall exactly. With d=L-r-1,
    # n=(-sqrt(3)/2,-1/2), e=(1/2,-sqrt(3)/2), and
    # u=sqrt(1-d²/4), 9=3+(d/2)e+u*n and 10=3+d*e.
    # Substitution in 11=9+Rot(-120deg)(10-9) gives
    # 11=3-(d/2+sqrt(3)*u)*(1/2,sqrt(3)/2).
    require((p[11][1]-p[16][1]).lo>0,"left-wall order")
    p[1]=meet(p[16],p[11],-1)
    p[2]=meet(p[1],p[18],+1)
    p[15]=meet(p[2],p[8],+1)
    return p


def closure(L):
    p=build(L)
    return sq(sub(p[12],p[15]))-1


def direction(q):
    require(q.lo>0 or q.hi<0,"undecided endpoint sign")
    return 1 if q.lo>0 else -1


def bracket():
    lo,hi=map(Fraction,("4.9148444095428","4.9148444095429"))
    # Check all square roots and denominators across the FULL starting
    # interval before applying the intermediate value theorem.
    build(I(I.lift(lo).lo,I.lift(hi).hi))
    sign=direction(closure(I.lift(lo)))
    require(sign != direction(closure(I.lift(hi))),"no sign change")
    for _ in range(52):
        mid=(lo+hi)/2
        if direction(closure(I.lift(mid)))==sign:
            lo=mid
        else:
            hi=mid
    require(direction(closure(I.lift(lo)))==sign and
            direction(closure(I.lift(hi)))==-sign,"lost root bracket")
    return lo,hi


def verify(R=65536,scale=10**8):
    require(type(R) is int and R>0 and type(scale) is int and scale>0,"invalid scale")
    S=5*R
    lo,hi=bracket()
    L=I(I.lift(lo).lo,I.lift(hi).hi)
    pts=build(L)
    require(set(pts)==set(range(1,19)),"missing site")
    # These are construction identities, independent of the widths of
    # the interval enclosures. The single additional contact 12--15
    # holds by the choice of a closure root.
    links={5:(13,16),13:(18,16),6:(7,17),7:(17,),4:(18,7),
           8:(4,17,14),10:(14,9,12),9:(3,12,11),11:(12,1),1:(16,2),
           2:(18,15),15:(8,12)}
    exact={tuple(sorted((i,j))) for i,neighbors in links.items() for j in neighbors}
    require(len(exact)==26,"contact census")
    wall_sets=[{5,13,18,7,6},{5,16,11,3},{6,17,14,10,3}]
    g=I.lift(3).sqrt()
    triples={}
    walls={}
    for i,(x,y) in pts.items():
        w=[2*y/g,x-y/g,L-x-y/g]
        walls[i]=[]
        for t in range(3):
            if i in wall_sets[t]:
                require(w[t].lo<=0<=w[t].hi,("wall identity inconsistent",i,t))
                w[t]=I.lift(0)
                walls[i].append(t)
            else:
                require(w[t].lo>0,("missing strict wall margin",i,t))
        # The three coordinates sum to L identically.
        if len(walls[i])==2:
            w[next(t for t in range(3) if t not in walls[i])]=L
        triples[i]=w
    contacts=[]
    for i,j in combinations(sorted(pts),2):
        test=sq(sub(pts[i],pts[j]))-1
        if (i,j) in exact:
            require(test.lo<=0<=test.hi,("contact identity inconsistent",i,j))
            contacts.append([i,j,[(scale*(a-b)).nearest()
                                  for a,b in zip(triples[i],triples[j])]])
        else:
            require(test.lo>0,("unexpected pair or unresolved separation",i,j))
    cells=[(i,j,m-i-j) for m in (4,3) for i in range(m+1) for j in range(m-i+1)]
    grid=[]
    for perm in permutations(range(3)):
        reference={}
        for i,w in triples.items():
            z=[I.lift(S if t not in walls[i] else 0) if len(walls[i])==2
               else S*w[t]/L for t in perm]
            slots=[k for k,c in enumerate(cells)
                   if all(n*R*DEN<=q.lo and q.hi<=(n+1)*R*DEN for n,q in zip(c,z))]
            require(len(slots)==1 and slots[0] not in reference,("unresolved cell",i,perm,slots))
            reference[slots[0]]=[i,[n.nearest() for n in z]]
        grid.append(dict(permutation=perm,cells=reference))
    return dict(center_triangle_side_interval=[str(lo),str(hi)], contacts=contacts,
                wall_axes=walls,reference_shapes=grid,pairs_checked=153,grid_sum=S,
                contact_scale=scale)


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
