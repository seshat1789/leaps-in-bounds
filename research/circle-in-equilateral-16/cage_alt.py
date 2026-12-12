"""Independent cage proof using a dyadic disk cover of the exterior.

For each fixed frame this verifies that the full set of possible extra points
at separation >=1 is ABC intersected with the three *closed exteriors* of
the unit disks at 4,5,10. Both frames give the same set. It does not assert
that all other distances are strictly greater than 1 on its boundary.

The exterior proof uses no circle-circle root enumeration. A strict interior
witness expands the three corners radially. The three resulting trapezoids
are in the appropriate disks by convexity. Dyadic boxes cover the remaining
exterior. Every accepted box has a separately checkable sufficient reason.
"""
from fractions import Fraction as F
import json

import alternate as alt

I=alt.Interval
K=alt.K


def minus(a,b):
    return a[0]-b[0],a[1]-b[1]


def det(a,b):
    return a[0]*b[1]-a[1]*b[0]


def form(a,b):
    """Twice the metric inner product."""
    return 2*a[0]*b[0]+a[0]*b[1]+a[1]*b[0]+2*a[1]*b[1]


def cage(s):
    k=(s[4][0]+s[5][1])/3
    return ((k,k),(s[10][0],s[10][1]-1),
            (s[5][0]+s[10][0]-s[6][0],s[5][1]+s[10][1]-s[6][1]))


def q(a,b):
    return alt.norm(a,b)


def prove(root_symbol,reduce,frame,symbols,tri,exact,board):
    """Uniform interval signs, supplemented by exact quadratic identities."""
    def sign(n,p):
        n=I.of(n)
        if n.l>0:return 1
        if n.h<0:return -1
        coeff=reduce(p)
        if not coeff:return 0
        # The closure polynomial vanishes at every isolated closure root.
        m=next(iter(root_symbol))
        fac=coeff.get(m,0)/root_symbol[m]
        alt.need(all(coeff.get(k,0)==fac*root_symbol.get(k,0)
                     for k in coeff.keys()|root_symbol.keys()),"undecided sign")
        return 0

    sw=(F(119,100),)*2
    watch=[(4,5),(4,10),(5,10)]
    boundary=[]
    for n,(v,vp) in enumerate(zip(tri,exact)):
        active=[]
        for i,(site,sp) in enumerate(zip(frame,symbols)):
            h=sign(q(v,site)-1,q(vp,sp)-1)
            alt.need(h>=0,("infeasible proposed corner",n,i))
            if not h:active.append(i)
        alt.need(set(watch[n])<=set(active),("missing defining bonds",n,active))
        boundary.append(active)
        alt.need(min(I.of(v[0]).l,I.of(v[1]).l,(board-v[0]-v[1]).l)>0,"corner outside")
    # Positive orientation and strict location of the common witness inside.
    cyc=[(0,1,2),(1,2,0),(2,0,1)]
    for i,j,k in cyc:
        alt.need(det(minus(tri[j],tri[i]),minus(tri[k],tri[i])).l>0,"degenerate triangle")
        alt.need(det(minus(tri[j],tri[i]),minus(sw,tri[i])).l>0,"witness outside cage")
    # Exhibit an actual open neighborhood: |du|,|dv|<eps loses at most
    # sqrt(3)*eps in Q-norm. The witness is strictly clear of all 15 sites.
    eps=F(1,100)
    for _ in range(60):
        if all(I.of(q(sw,p)-(1+2*eps)**2).l>0 for p in frame) and all(
            det(minus(tri[j],tri[i]),minus((sw[0]+u*eps,sw[1]+v*eps),tri[i])).l>0
            for i,j,k in cyc for u in (-1,1) for v in (-1,1)):
            break
        eps/=2
    else:
        raise ValueError("could not certify positive area")

    def cleared(site,sp):
        # If a vertex minimizes squared distance over ABC, its directional
        # derivatives along both incident edges are nonnegative. Otherwise a
        # separating side line suffices: metric distance² to its line is
        # 3*det(edge,v-site)^2 / (4*Q(edge)).
        for i,j,k in cyc:
            d=minus(tri[i],site)
            dp=minus(exact[i],sp)
            if all(sign(form(d,minus(tri[z],tri[i])),form(dp,minus(exact[z],exact[i])))>=0
                   for z in (j,k)):
                return True  # all vertex distances were checked above
        for i,j,k in cyc:
            e=minus(tri[j],tri[i])
            h=det(e,minus(site,tri[i]))
            if I.of(h).h<0 and (3*h*h-4*q(tri[j],tri[i])).l>0:
                return True
        return False

    for i,p in enumerate(frame):
        if i not in (4,5,10):
            alt.need(cleared(p,symbols[i]),("redundant disk not certified",i))

    # From a point in ABC to its expanded triangle, the portion outside ABC
    # is the union of three trapezoids. The two new vertices in each are
    # strictly inside its blocking disk, the two old ones on its circle.
    # Any point of the trapezoid outside ABC has a positive coefficient on
    # a new vertex in each convex representation, hence is strictly blocked.
    for factor in (F(2),F(3,2),F(5,4),F(9,8),F(17,16),F(33,32)):
        outer=[tuple(sw[t]+factor*(v[t]-sw[t]) for t in (0,1)) for v in tri]
        if all(I.of(q(outer[i],frame[c])-1).h<0 and I.of(q(outer[j],frame[c])-1).h<0
               for (i,j,k),c in zip(cyc,(4,10,5))):
            break
    else:
        raise ValueError("no strict trapezoid certificate")

    # Work in dyadic grid integers for speed. Scale exact sites, vertices
    # and board OUTWARD to 2^-30; no approximate point is substituted.
    unit=1<<30
    def box(p):
        return tuple((I.of(z).l*unit//K,-((-I.of(z).h*unit)//K)) for z in p)
    centers=[box(p) for p in frame]
    board_hi=-((-board.h*unit)//K)
    cornerlines=[]
    for i,j,k in cyc:
        a,b=outer[i],outer[j]
        dx,dy=minus(b,a)
        # det(b-a,(u,v)-a) = -dy*u+dx*v+dy*ax-dx*ay.
        aa,bb,cc=[I.of(t) for t in (-dy,dx,dy*a[0]-dx*a[1])]
        cornerlines.append((aa.l,bb.l,cc.l))
    # Coefficient lower bounds work because all search coordinates are >=0.
    def in_triangle(x,y,h):
        return all(a*(x+(h if a<0 else 0))+b*(y+(h if b<0 else 0))+c*unit>0
                   for a,b,c in cornerlines)
    def in_disk(x,y,h):
        for (u0,u1),(v0,v1) in centers:
            # The attainable differences lie in this rectangle. A convex
            # quadratic on a rectangle is bounded above at its corners.
            if all(u*u+u*v+v*v<unit*unit for u in (x-u1,x+h-u0)
                   for v in (y-v1,y+h-v0)):
                return True
        return False
    # [0,8]^2 contains the entire center triangle. Every recursive split
    # covers the complete parent including the seams.
    alt.need(board_hi<8*unit,"initial square too small")
    stack=[(0,0,8*unit)]
    leaves=[0,0,0]
    while stack:
        x,y,h=stack.pop()
        if x+y>board_hi:
            leaves[0]+=1
        elif in_triangle(x,y,h):
            leaves[1]+=1
        elif in_disk(x,y,h):
            leaves[2]+=1
        else:
            alt.need(h>1,("uncovered box",x,y,h,unit))
            k=h//2
            stack.extend((x+u,y+v,k) for u,v in ((0,0),(0,k),(k,0),(k,k)))
    return dict(vertex_contacts=boundary,outer_scale=str(factor),free_box_radius=str(eps),
                leaves_outside_board=leaves[0],leaves_inside_expansion=leaves[1],
                leaves_strictly_in_disk=leaves[2])


def verify():
    # Confirm the complete underlying 15-site construction first.
    alt.verify()
    _,sym,reduce=alt.algebraic_audit()
    lo,hi=alt.isolate()
    L,frames=alt.construct(I(I.of(lo).l,I.of(hi).h),I.sqrt)
    closure=reduce(q(sym[0][6],sym[0][10])-1)
    alt.need(closure,"expected a nontrivial closure equation")
    exact=cage(sym[0])
    for a,b in zip(exact,cage(sym[1])):
        alt.need(all(not reduce(a[t]-b[t]) for t in (0,1)),"cages differ")
    tri=cage(frames[0])
    return [prove(closure,reduce,f,s,tri,exact,L) for f,s in zip(frames,sym)]


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
