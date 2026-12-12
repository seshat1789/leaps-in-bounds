"""Exact characterization of the sixteenth site's feasible set."""
from construction import (bracket,basis,L,a,b,W,FRAMES,FREE,identity,form,
                          I,DEN,F,require,isqrt,combinations,json)


def length2(p,q):
    u,v=p[0]-q[0],p[1]-q[1]
    return u.square()+u*v+v.square()


def optional_sqrt(x):
    # Enclose every possible real square root. A tangency needs no
    # classification if even the enlarged intersection fails another test.
    if x.hi<0:return None
    return I(isqrt(max(0,x.lo)*DEN),isqrt(x.hi*DEN)+1)


def crossing(p,q):
    d=length2(p,q)
    z=optional_sqrt((4-d)/(12*d))
    if z is None:return []
    x,y=q[0]-p[0],q[1]-p[1]
    return [((p[0]+q[0])/2+s*z*(x+2*y),
             (p[1]+q[1])/2-s*z*(2*x+y)) for s in (1,-1)]


def cross(p,q,w):
    return (q[0]-p[0])*(w[1]-p[1])-(q[1]-p[1])*(w[0]-p[0])


def verify():
    lo,hi=bracket()
    w=basis(I(I.lift(lo).lo,I.lift(hi).hi))
    side=L.interval(w)
    def pt(z):return tuple(form(t).interval(w) for t in z)
    U=((a+b)/3,)*2
    V=(W[0],W[1]-1)
    free=pt(FREE)
    results=[]
    for f,model in enumerate(FRAMES):
        sites=list(map(pt,model))
        # Two triple intersections are algebraic identities. The third
        # corner is a circle crossing with positive x-offset.
        incidence=[(3,4,5),(4,10,11 if f==0 else 14),(5,10)]
        for P,triple in zip([U,V],incidence[:2]):
            for i in triple:
                require(identity(P[0]-model[i][0],P[1]-model[i][1]),'triple intersection')
        require((4-length2(sites[5],sites[10])).lo>0,'transverse')
        triangle=[pt(U),pt(V),crossing(sites[5],sites[10])[0]]
        for k,r in enumerate(triangle):
            require(min(r[0].lo,r[1].lo,(side-r[0]-r[1]).lo)>0,'inside walls')
            require(cross(r,triangle[(k+1)%3],free).lo>0,'test site not interior')
            for i,q in enumerate(sites):
                if i not in incidence[k]:
                    require(length2(r,q).lo>DEN,'missing contact')
        require(cross(*triangle).lo>0,'vertex orientation')
        # The longest chord of the hull connects its two triple contacts.
        diameter=length2(triangle[0],triangle[1])
        require(diameter.lo>max(length2(triangle[k],triangle[2]).hi for k in (0,1)),'diameter')
        require(diameter.lo>F("0.17405952")**2*DEN and diameter.hi<F("0.17405953")**2*DEN,
                'diameter enclosure')
        def excluded(z):
            return (min(z[0].hi,z[1].hi,(side-z[0]-z[1]).hi)<0 or
                    any(length2(z,q).hi<DEN for q in sites))
        # An extreme point of the feasible set needs two active boundaries.
        # Wall pairs give the already occupied vertices.
        for j in (0,1,2):
            require(excluded(sites[j]),'triangle corner')
        wall=0
        for p in sites:
            coords=[*p,side-p[0]-p[1]]
            for k in range(3):
                x,y=coords[k],coords[(k+1)%3]
                t=optional_sqrt(4-3*x.square())
                if t is None:continue
                for s in (-1,1):
                    h=y+(x+s*t)/2
                    z=[(I.lift(0),h),(side-h,I.lift(0)),(h,side-h)][k]
                    require(excluded(z),'wall contact survives')
                    wall+=1
        circles=0
        valid=0
        for i,j in combinations(range(15),2):
            possible=crossing(sites[i],sites[j])
            circles+=len(possible)
            keep=[p for p in possible if not excluded(p)]
            expected=[n for n,ids in enumerate(incidence) if i in ids and j in ids]
            require(len(keep)==len(expected),('unresolved intersection',i,j))
            if expected:
                # The corresponding exact vertex is a feasible intersection
                # by construction. Exclusion of the other branch suffices.
                require(len(possible)==2 and len(keep)==1,'intersection count')
                valid+=1

        # On the triangle, all disks other than 4,5,10 can be ignored.
        # At a selected vertex r, certify the affine lower bound
        # Q(p-c) >= Q(p-c)-Q(p-r) on all vertices p.
        guards=(4,5,10)
        for i,q in enumerate(sites):
            if i in guards:continue
            k=next((k for k,t in enumerate(incidence) if i in t),0)
            r=triangle[k]
            for j,p in enumerate(triangle):
                if k==j and i in incidence[k]:continue
                require((length2(p,q)-length2(p,r)).lo>DEN,('affine support',i,k,j))
        # At a shared vertex of two exclusion circles, the sum of their
        # two outward linearizations is strictly positive elsewhere in
        # the triangle. Thus their closed caps touch only at the vertex.
        for k,r in enumerate(triangle):
            i,j=sorted(set(guards)&set(incidence[k]))
            for m,p in enumerate(triangle):
                if k==m:continue
                require((length2(p,sites[i])+length2(p,sites[j])-2*length2(p,r)).lo>2*DEN,
                        'caps may overlap')
        radius=max(length2(free,v).hi for v in triangle)
        require(all(length2(free,sites[i]).lo>DEN+radius for i in guards),'star center')
        results.append(dict(frame=f,wall_candidates=wall,circle_candidates=circles,
                            retained_pairs=valid,corners=3,guards=guards))
    return results


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
