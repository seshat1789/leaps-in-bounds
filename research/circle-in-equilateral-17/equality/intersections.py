"""Exact convex-hull audit of the seventeenth site's feasible region for core A.

The triangle listed in the result is an enclosure, not a claim that every
point inside it is feasible. Each candidate is P + U sqrt(W), where P,U
and W have coefficients in Q(sqrt(3)). No tolerance or root approximation
is used. A candidate generated multiple ways is counted once per source.
"""
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations


@dataclass(frozen=True)
class K:
    a: Fraction
    b: Fraction = Fraction(0)

    def __post_init__(self):
        object.__setattr__(self,"a",Fraction(self.a))
        object.__setattr__(self,"b",Fraction(self.b))

    @staticmethod
    def lift(x):
        return x if isinstance(x,K) else K(x)

    def __add__(self, other):
        y=self.lift(other)
        return K(self.a+y.a,self.b+y.b)

    __radd__=__add__

    def __neg__(self):
        return K(-self.a,-self.b)

    def __sub__(self, other):
        return self + (-self.lift(other))

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        y=self.lift(other)
        return K(self.a*y.a+3*self.b*y.b,self.a*y.b+self.b*y.a)

    __rmul__=__mul__

    def __truediv__(self, other):
        y=self.lift(other)
        d=y.a*y.a-3*y.b*y.b
        return self*K(y.a/d,-y.b/d)

    def sign(self):
        return radical_sign(self.a,self.b,Fraction(3),lambda x:(x>0)-(x<0))

    def serial(self):
        return [str(self.a),str(self.b)]


def radical_sign(a,b,w,base_sign):
    """Sign of a+b sqrt(w), including w=0 and exact cancellation."""
    sa,sb,sw=base_sign(a),base_sign(b),base_sign(w)
    if sw<0:
        raise ValueError("negative radicand")
    if sb==0 or sw==0:
        return sa
    if sa==0 or sa==sb:
        return sb
    return sa*base_sign(a*a-b*b*w)


def dot(u,v):
    return u[0]*v[0]+u[1]*v[1]


def add(u,v):
    return u[0]+v[0],u[1]+v[1]


def sub(u,v):
    return u[0]-v[0],u[1]-v[1]


def scale(u,factor):
    return u[0]*factor,u[1]*factor


def perp(u):
    return -u[1],u[0]


Z=K(0)
ONE=K(1)
G=K(0,1)
H=G/2
B=H+ONE/2
A=B+1
RADIUS=B-1
ORIGIN=(Z,Z)
SITES=[(x,y) for y,xs in [
    (Z,(-A,-B,B,A)),(H,(-(A-ONE/2),-H,H,A-ONE/2)),(B,(Z,)),
    (2*H,(-B,B)),(B+H,(-ONE/2,ONE/2)),(B+H+1,(-ONE/2,ONE/2)),
    (B+2*H+1,(Z,))] for x in xs]
# Interior convention n.p >= c.
WALLS=[((Z,ONE),Z),((G,-ONE),-G*A),((-G,-ONE),-G*A)]
HULL=[(-RADIUS,Z),(RADIUS,Z),(Z,RADIUS)]
NORMALS=[(ONE,ONE),(-ONE,ONE)]


@dataclass(frozen=True)
class Candidate:
    p: tuple
    u: tuple = ORIGIN
    w: K = Z

    def affine(self,n,c):
        return radical_sign(dot(n,self.p)-c,dot(n,self.u),self.w,K.sign)

    def circle(self,center):
        v=sub(self.p,center)
        return radical_sign(dot(v,v)+self.w*dot(self.u,self.u)-1,
                            2*dot(v,self.u),self.w,K.sign)

    def feasible(self):
        return (all(self.affine(n,c)>=0 for n,c in WALLS)
                and all(self.circle(s)>=0 for s in SITES))

    def equals(self,point):
        return self.affine((ONE,Z),point[0])==self.affine((Z,ONE),point[1])==0

    def serial(self):
        return {"P":[v.serial() for v in self.p],"U":[v.serial() for v in self.u],
                "W":self.w.serial()}


def roots(p,u,w):
    sw=w.sign()
    if sw==0:
        yield Candidate(p)
    elif sw>0:
        for unit in (1,-1):
            yield Candidate(p,scale(u,unit),w)


def candidates():
    for (i,(n,c)),(j,(m,d)) in combinations(enumerate(WALLS),2):
        det=n[0]*m[1]-n[1]*m[0]
        p=((c*m[1]-n[1]*d)/det,(n[0]*d-c*m[0])/det)
        yield "wall_wall",(i,j),Candidate(p)
    for i,center in enumerate(SITES):
        for j,(n,c) in enumerate(WALLS):
            normal2=dot(n,n)
            delta=c-dot(n,center)
            foot=add(center,scale(n,delta/normal2))
            for q in roots(foot,perp(n),(1-delta*delta/normal2)/normal2):
                yield "circle_wall",(i,j),q
    for (i,p),(j,q) in combinations(enumerate(SITES),2):
        v=sub(q,p)
        mid=scale(add(p,q),ONE/2)
        for x in roots(mid,perp(v),ONE/dot(v,v)-ONE/4):
            yield "circle_circle",(i,j),x
    # On a single smooth circle any stationary support point for n.p has
    # p-center parallel to n. Test both signs, even though only maxima matter.
    for i,p in enumerate(SITES):
        for j,n in enumerate(NORMALS):
            for x in roots(p,n,ONE/dot(n,n)):
                yield "stationary",(i,j),x


def run():
    if len(set(SITES))!=16 or any(Candidate(p).circle(q)<0 for p,q in combinations(SITES,2)):
        raise ValueError("invalid core")
    if any(Candidate(p).affine(n,c)<0 for p in SITES for n,c in WALLS):
        raise ValueError("core outside board")
    # Compactness gives a maximizer for each signed sloping support. Interior
    # points cannot maximize a nonconstant linear function. On one active wall
    # it has a nonzero tangential derivative (all six determinants below are
    # nonzero). With a single circular boundary a maximizer is stationary.
    # Any remaining maximizer is an intersection of two distinct boundaries.
    if any((n[0]*m[1]-n[1]*m[0]).sign()==0 for n in NORMALS for m,_ in WALLS):
        raise ValueError("a support is constant on a board side")
    total,accepted,locations=Counter(),Counter(),Counter()
    others=[]
    violations=[]
    for kind,source,p in candidates():
        total[kind]+=1
        if not p.feasible():
            continue
        accepted[kind]+=1
        vertex=next((i for i,h in enumerate(HULL) if p.equals(h)),None)
        locations[str(vertex) if vertex is not None else "other"]+=1
        if vertex is None and kind!="stationary":
            others.append({"kind":kind,"source":source,"point":p.serial()})
        if any(p.affine(n,RADIUS)>0 for n in NORMALS):
            violations.append({"kind":kind,"source":source,"point":p.serial()})
    attained=[Candidate(p).feasible() for p in HULL]
    return {"core_sites":len(SITES),"tested_by_source":total,"feasible_by_source":accepted,
            "feasible_candidate_locations":locations,"other_feasible_intersections":others,
            "outside_proposed_hull":violations,"attained_left_right_top":attained,
            "convex_hull_equals_proposed_triangle":all(attained) and not violations}


if __name__=="__main__":
    result=run()
    print(json.dumps(result,sort_keys=True,indent=2))
    if not result["convex_hull_equals_proposed_triangle"]:
        raise SystemExit(1)
