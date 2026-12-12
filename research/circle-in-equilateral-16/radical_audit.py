"""Independent exact contact-closure audit for the two sixteen-site packings.

python radical_audit.py

The verifier works in Q[g]/(P), without floating point, intervals, root
approximations, or any of the construction and certificate modules. Signs
are Sturm–Tarski queries on the entire positive half-line. The check covers
the construction and its contact closure, not the global packing bound.
No negative g can be relevant to sixteen unit-separated sites: for L<3,
a threefold subdivision gives nine triangles each of diameter L/3<1.
The remaining endpoint g=0 is not a root. Uniqueness of the recovered
coordinates refers to the displayed wall labels and affine site chart.
"""
import json
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import gcd, lcm


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


# Rational polynomials in ascending coefficient order; () represents zero.
def trim(p):
    p = list(p)
    while p and not p[-1]:
        p.pop()
    return tuple(p)


def plus(a,b):
    return trim((a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0)
                for i in range(max(len(a),len(b))))


def times(a,b):
    if not a or not b:
        return ()
    c=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            c[i+j]+=x*y
    return trim(c)


def neg(a):
    return tuple(-x for x in a)


def divide(a,b):
    check(bool(b),"zero polynomial divisor")
    rem=a
    quotient=[Q(0)]*max(0,len(a)-len(b)+1)
    while len(rem)>=len(b):
        i=len(rem)-len(b)
        c=Q(rem[-1])/b[-1]
        quotient[i]=c
        rem=plus(rem,(0,)*i+tuple(-c*x for x in b))
    return trim(quotient),rem


def at(a,x):
    y=Q(0)
    for c in reversed(a):
        y=y*x+c
    return y


P=(-2096,-3328,-3188,-2800,-680,572,454,308,115,24,9)
DERIV=tuple(i*P[i] for i in range(1,len(P)))


def primitive(a):
    if not a:
        return a
    den=lcm(*(Q(c).denominator for c in a))
    integers=tuple(int(c*den) for c in a)
    d=gcd(*integers)
    return tuple(i//d for i in integers)


def variation(values):
    signs=[v>0 for v in values if v]
    return sum(a!=b for a,b in zip(signs,signs[1:]))


@lru_cache(maxsize=None)
def tarski(q):
    """Variation at zero minus variation at +infinity for P' q / P."""
    seq=[P]
    rem=primitive(divide(times(DERIV,q),P)[1])
    while rem:
        seq.append(rem)
        rem=primitive(neg(divide(seq[-2],seq[-1])[1]))
    return variation(p[0] for p in seq)-variation(p[-1] for p in seq)


class K:
    """Evaluation at the unique positive g with P(g)=0."""
    def __init__(self,p):
        self.p=divide(trim(p),P)[1]

    @staticmethod
    def lift(x):
        return x if isinstance(x,K) else K((Q(x),))

    def __add__(self,x):
        if not isinstance(x,(K,Q,int)): return NotImplemented
        return K(plus(self.p,K.lift(x).p))

    __radd__=__add__

    def __neg__(self):
        return K(neg(self.p))

    def __sub__(self,x):
        return self+(-x)

    def __rsub__(self,x):
        return -self+x

    def __mul__(self,x):
        if not isinstance(x,(K,Q,int)): return NotImplemented
        return K(times(self.p,K.lift(x).p))

    __rmul__=__mul__

    def __truediv__(self,x):
        # A Bezout certificate is required for every inversion; no
        # irreducibility assumption is needed for these operations.
        a,b=P,K.lift(x).p
        u,v=(),(Q(1),)
        while b:
            q,r=divide(a,b)
            a,b=b,r
            u,v=v,plus(u,neg(times(q,v)))
        check(len(a)==1,"noninvertible rational-function denominator")
        inverse=K(tuple(c/a[0] for c in u))
        check((inverse*K.lift(x)-1).p==(),"failed inverse")
        return self*inverse

    def sign(self):
        s=tarski(self.p)
        check(s in (-1,0,1),"unexpected sign query")
        return s


class Quadratic:
    """Formal pair A+B*r, with r²=g*r+(1−g²)/3."""
    def __init__(self,a,b,g):
        self.a,self.b,self.g=a,b,g

    def lift(self,x):
        return x if isinstance(x,Quadratic) else Quadratic(x,0,self.g)

    def __add__(self,x):
        x=self.lift(x)
        return Quadratic(self.a+x.a,self.b+x.b,self.g)

    __radd__=__add__

    def __neg__(self):
        return Quadratic(-self.a,-self.b,self.g)

    def __sub__(self,x):
        return self+(-x)

    def __rsub__(self,x):
        return -self+x

    def __mul__(self,x):
        x=self.lift(x)
        c=self.b*x.b
        return Quadratic(self.a*x.a+c*(1-self.g*self.g)*Q(1,3),
                         self.a*x.b+self.b*x.a+c*self.g,self.g)

    __rmul__=__mul__


def closure(g,r):
    """Return C0,C1 with C0+C1*b=0 and its norm for the wall variable b.

    Use Q(x,y)=x²+xy+y². Let p and b be the two wall coordinates of
    sites 4 and 5. Their shared unit neighbor with the origin yields
    p²−pb+b²=3. Site 11 of A is (2+r,r); its two unit neighbors on the
    horizontal wall have abscissae p=2+3r−g and 2+g. Contact 11–13 in A
    and 12–1 in B give Q(r−g,r)=1, so 3r²−3gr+g²−1=0 in both charts.

    Put u=2+2r−g (the abscissa of site 10). Site 6=(X,Y) is at unit
    distance from the two wall points (0,b) and (0,g+2), hence
    X+2Y=b+g+2 and 3X²=A=4−(g+2−b)². Site 10 has x+2y=4+g.
    Its unit contact with 6 gives 3(X−u)²=B=4−(b−2)².
    Consequently 6uX=A+3u²−B and (A+3u²−B)²−12u²A=0.
    Reduce this polynomial using b²=p*b+3−p². Its norm over b is
    independent of choosing a square-root branch at any step.
    """
    p=3*r+(2-g)
    u=2*r+(2-g)
    h=3*u*u+4-(g+2)*(g+2)
    t=2*g
    v=3-p*p
    a0=p*p+1-(g+2)*(g+2)
    a1=2*(g+2)-p
    c0=h*h+v*t*t-12*u*u*a0
    c1=2*h*t+p*t*t-12*u*u*a1
    return c0,c1,c0*c0+c0*c1*p-c1*c1*v


def resultant(g):
    r=Quadratic(Q(0),Q(1),g)
    _,_,q=closure(g,r)
    return q.a*q.a+g*q.a*q.b-(1-g*g)*q.b*q.b*Q(1,3)


def norm(p,q):
    x,y=p[0]-q[0],p[1]-q[1]
    return x*x+x*y+y*y


def run():
    # With g,r,b of weight one the original equation has degree at most
    # four; each of the two monic quadratic reductions does not increase
    # total degree. Each norm doubles it at most. Seventeen distinct
    # rational evaluations therefore certify a polynomial identity.
    multiplier=resultant(Q(0))/P[0]
    check(multiplier!=0,"identically zero eliminant")
    for k in range(-8,9):
        check(resultant(Q(k))==multiplier*at(P,Q(k)),("eliminant mismatch",k))
    # P(g)/g^4 increases strictly on g>0: all negative-coefficient
    # terms have degree at most four, all positive terms degree at least
    # five. Its limits at 0+ and infinity are −infinity and +infinity.
    check(all(c<0 for c in P[:5]) and all(c>0 for c in P[5:]),"positive-root argument")
    check(tarski((Q(1),))==1,"positive-root census")
    g=K((0,1)); L=g+3
    # Reverse the two eliminations. These three actual inversions certify
    # that at the positive root the radical lifts are UNIQUE in our chart.
    _,_,lin=closure(g,Quadratic(0,1,g))
    r=-K.lift(lin.a)/lin.b
    c0,c1,_=closure(g,r)
    b=-c0/c1
    p=2+3*r-g
    u=2+2*r-g
    d=g+2-b
    A=4-d*d
    B=4-(b-2)*(b-2)
    X=(A+3*u*u-B)/(6*u)
    Y=(b+g+2-X)/2
    check(not (3*r*r-3*g*r+g*g-1).p and not (b*b-p*b+p*p-3).p,"spurious root")
    check(not (3*X*X-A).p and not (3*(X-u)*(X-u)-B).p,"spurious radical lift")
    check(all(z.sign()==1 for z in (g-2*r,2*b-p,X)),"incorrect radical branch")
    shared=[(0,0),(L,0),(0,L),((2*p-b)/3,(2*b-p)/3),(p,0),(0,b),
            (X,Y),(0,L-1),(1,L-1),(2,L-2),(u,1+g-r)]
    extra=[[(2+r,r),(2+r,1+r),(L-1,0),(L-1,1)],
           [(p+1,0),(3+r,r),(3,L-3),(u+1,g-r)]]
    common={(0,3),(3,4),(3,5),(5,6),(6,7),(6,10),(7,8),(2,7),(2,8),(8,9),(9,10)}
    edges=[{(4,11),(11,13),(11,12),(1,13),(13,14),(1,14),(12,14),(10,12),(9,12)},
           {(4,11),(10,14),(12,14),(11,14),(13,14),(9,13),(11,12),(12,13),(1,12)}]
    walls=[({0,2,5,7},{0,1,4,13},{1,2,8,9,14}),
           ({0,2,5,7},{0,1,4,11},{1,2,8,9,13})]
    for j in range(2):
        frame=[tuple(map(K.lift,pt)) for pt in shared+extra[j]+[(Q(119,100),Q(119,100))]]
        for i,(x,y) in enumerate(frame):
            for axis,dist in enumerate((x,y,L-x-y)):
                check(dist.sign()==(0 if i in walls[j][axis] else 1),("wall",j,i,axis))
        for i,k in combinations(range(16),2):
            expected=0 if (i,k) in common|edges[j] else 1
            check((norm(frame[i],frame[k])-1).sign()==expected,("distance",j,i,k))
    return {"eliminant_in_g_ascending":P,"resultant_multiplier":str(multiplier),
            "positive_roots":1,"contact_lifts_at_positive_root":1,
            "sites_per_frame":16,"pair_signs_checked":240,"wall_signs_checked":96}


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True))
