"""Independent exact reconstruction of Graham--Lubachevsky Fig. 5.11 (19a).

python algebra.py prints a JSON receipt. verify() returns that same dictionary.
Point keys in the output use the printed figure labels, not row indices.
The axes of the sum-plane triples are (2y/sqrt(3), a+x-y/sqrt(3),
a-x-y/sqrt(3)), for base endpoints (-a,0),(a,0). Rounded contacts
use 10000*(triple_i-triple_j), directed by increasing printed label.

Arithmetic reduces polynomials modulo the stated equations for b and t;
nonzero signs are independently certified by rational interval evaluation
at the isolated real roots. No irreducibility or root-separation estimate
is required. An undecided comparison or rounding tie raises an exception.
"""
import json
from fractions import Fraction as F
from itertools import combinations, permutations
from math import isqrt


def check(ok, message):
    if not ok:
        raise ValueError(message)


def cubic(x):
    return 2*x**3-9*x*x+7*x+2


def root_bounds():
    lo,hi = F(13,10),F(7,5)
    check(cubic(lo)>0>cubic(hi), "cubic endpoint signs")
    # 6x²−18x+7 < 0 throughout [lo,hi].
    check(6*hi*hi-18*lo+7 < 0, "monotonicity")
    for _ in range(120):
        mid = (lo+hi)/2
        if cubic(mid)>0:
            lo=mid
        else:
            hi=mid
    def rad(x):
        return 1+4*x-F(4,3)*x*x
    # rad is increasing for x<3/2. Use outward dyadic square roots.
    scale = 1<<120
    tl = F(isqrt(int(scale*scale*rad(lo))),scale)
    tu = F(1+isqrt(int(scale*scale*rad(hi))),scale)
    check(0<tl and tl*tl<=rad(lo)<=rad(hi)<=tu*tu, "square root enclosure")
    return (lo,hi),(tl,tu)


def interval_product(x,y):
    p=[a*b for a in x for b in y]
    return min(p),max(p)


class E:
    """Coefficients of 1,b,b²,t,bt,b²t. No division by field elements."""
    def __init__(self, value=0):
        self.v = value if isinstance(value,tuple) else (F(value),0,0,0,0,0)

    def __add__(self,other):
        other = lift(other)
        return E(tuple(a+b for a,b in zip(self.v,other.v)))

    __radd__=__add__

    def __neg__(self):
        return E(tuple(-a for a in self.v))

    def __sub__(self,other):
        return self + (-lift(other))

    def __rsub__(self,other):
        return lift(other) + (-self)

    def __mul__(self,other):
        other=lift(other)
        acc=[[F(0)]*7 for _ in range(2)]
        for i,x in enumerate(self.v):
            for j,y in enumerate(other.v):
                d=i%3+j%3
                power=i//3+j//3
                xy=x*y
                if power<2:
                    acc[power][d]+=xy
                else:
                    acc[0][d]+=xy
                    acc[0][d+1]+=4*xy
                    acc[0][d+2]-=F(4,3)*xy
        for row in acc:
            for d in range(6,2,-1):
                c=row[d]/2
                row[d-1]+=9*c
                row[d-2]-=7*c
                row[d-3]-=2*c
        return E(tuple(acc[0][:3]+acc[1][:3]))

    __rmul__=__mul__


def lift(x):
    return x if isinstance(x,E) else E(x)


B=E((0,1,0,0,0,0))
T=E((0,0,0,1,0,0))
S=327680
R=S//5


class Oracle:
    def __init__(self):
        self.b,self.t=root_bounds()
        lo,hi=self.b
        u,v=self.t
        self.basis=((1,1),(lo,hi),(lo*lo,hi*hi),(u,v),(lo*u,hi*v),(lo*lo*u,hi*hi*v))

    def interval(self,x):
        left=right=F(0)
        for coeff,(a,b) in zip(lift(x).v,self.basis):
            l,r=coeff*a,coeff*b
            left+=min(l,r)
            right+=max(l,r)
        return left,right

    def sign(self,x):
        x=lift(x)
        if not any(x.v):
            return 0
        l,r=self.interval(x)
        if l>0:return 1
        if r<0:return -1
        raise ArithmeticError(("undecided sign",x.v,l,r))

    def rounded(self,num,den):
        low,high=self.interval(den)
        check(low>0,"nonpositive denominator")
        l,r=interval_product(self.interval(num),(1/high,1/low))
        a,b=(l+F(1,2))//1,(r+F(1,2))//1
        check(a==b and self.sign(2*num-(2*a-1)*den)>0
              and self.sign((2*a+1)*den-2*num)>0, "ambiguous nearest integer")
        return a


def sites():
    # Coordinates are (D*x,D*y/sqrt(3)). Difference of the two squared
    # unit-contact equations gives the middle heights without square roots:
    # 12t*z_inner=3t²+1−2b, 12t*z_outer=3t²+(2b−3)t.
    D=12*T
    L=3+T
    a=F(1,2)*L
    pts={}
    for i,x in zip((13,9,5,15,17),(-a,-B,0,B,a)):
        pts[i]=(D*x,E())
    for i,j,x,height in [(12,3,B*F(1,2),3*T*T+1-2*B),
                         (11,14,(a+B)*F(1,2),3*T*T+(2*B-3)*T)]:
        pts[i]=(-D*x,height)
        pts[j]=(D*x,height)
    for row in [(10,6,4,16),(1,18,2),(8,19),(7,)]:
        n=len(row)-1
        for j,i in enumerate(row):
            pts[i]=(D*F(2*j-n,2),D*(a-F(n,2)))
    return pts,D,L


def diagram_contacts():
    edges=set()
    def edge(i,j):
        edges.add(tuple(sorted((i,j))))
    rows=[(10,6,4,16),(1,18,2),(8,19),(7,)]
    for row in rows:
        for i,j in zip(row,row[1:]):
            edge(i,j)
    for lower,upper in zip(rows,rows[1:]):
        for n,i in enumerate(upper):
            edge(i,lower[n]); edge(i,lower[n+1])
    for i,neighbors in [(11,(13,9,10)),(12,(9,5,6)),(3,(5,15,4)),(14,(15,17,16))]:
        for j in neighbors:
            edge(i,j)
    return edges


def verify():
    o=Oracle()
    pts,D,L=sites()
    area_scale=D*L
    check(set(pts)==set(range(1,20)), "figure indexing")
    triple={i:(2*z,area_scale*F(1,2)+x-z,area_scale*F(1,2)-x-z)
            for i,(x,z) in pts.items()}
    active={}
    for i,uvw in triple.items():
        check(o.sign(sum(uvw)-area_scale)==0,"sum plane")
        signs=[o.sign(q) for q in uvw]
        check(min(signs)>=0,("outside triangle",i))
        active[i]=[t for t,val in enumerate(signs) if val==0]
    walls=[{13,9,5,15,17},{13,10,1,8,7},{17,16,2,19,7}]
    check(all({i for i in pts if t in active[i]}==wall for t,wall in enumerate(walls)),
          "unexpected active wall")
    expected=diagram_contacts()
    contacts=[]
    for i,j in combinations(sorted(pts),2):
        x,z=pts[i]; y,w=pts[j]
        dx,dz=x-y,z-w
        metric=dx*dx+3*dz*dz
        sign=o.sign(metric-D*D)
        check(sign>=0 and (sign==0)==((i,j) in expected),("contact mismatch",i,j))
        ds=[a-b for a,b in zip(triple[i],triple[j])]
        check(o.sign(sum(d*d for d in ds)-2*metric)==0,"metric disagreement")
        if sign==0:
            contacts.append([i,j,[o.rounded(10000*d,D) for d in ds]])
    # Verify the upper-branch inequalities used before squaring.
    floor_cap=pts[10][1]
    check(all(o.sign(pts[i][1])>0 and o.sign(floor_cap-pts[i][1])>0
              for i in (11,12,3,14)), "wrong branch of a contact equation")
    cells=[(i,j,n-i-j) for n in (4,3) for i in range(n+1) for j in range(n+1-i)]
    grid=[]
    for perm in permutations(range(3)):
        reference={}
        for i,uvw in triple.items():
            w=[S*uvw[t] for t in perm]
            slots=[k for k,c in enumerate(cells) if all(
                o.sign(w[t]-R*c[t]*area_scale)>=0 and
                o.sign(R*(c[t]+1)*area_scale-w[t])>=0 for t in range(3))]
            check(len(slots)==1 and slots[0] not in reference,("ambiguous cell",perm,i,slots))
            reference[slots[0]]=[i,[o.rounded(q,area_scale) for q in w]]
        grid.append(dict(permutation=perm,cells=reference))
    def bounds(interval):
        return list(map(str,interval))
    return dict(b_interval=bounds(o.b),t_interval=bounds(o.t),
                center_triangle_side_interval=bounds(o.interval(L)),
                wall_axes=active,contacts=contacts,reference_shapes=grid,
                pairs_checked=171,grid_sum=S)


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
