"""Independent check of the geometric consequences in the triangle proof.

Each clause is tested by successively cutting a convex hull. A comparison
cycle is found anew for each supplied set, using weights and complements.
Only Python's exact integer and rational operations are used.
"""
from functools import cache
from fractions import Fraction
from itertools import product, combinations

AXES = range(3)


def check(test, why):
    if not test:
        raise ValueError(why)


@cache
def labels(k):
    return [v for level in (k-1, k-2) for v in product(range(k), repeat=3)
            if sum(v) == level]


@cache
def corners(k, i):
    u = labels(k)[i]
    up = sum(u) == k-1
    return tuple(tuple(u[j] + int((j == a) == up) for j in AXES)
                 for a in AXES)


def minus(x, y):
    return tuple(a-b for a, b in zip(x,y))


def norm(v):
    return sum(a*a for a in v)


def hull(points):
    """Extreme points in the zero-sum plane projected on the first two axes."""
    p = sorted(set(points))
    if len(p) <= 2:
        return p

    def chain(order):
        out = []
        for v in order:
            while len(out) > 1:
                a, b = out[-2:]
                cross = ((b[0]-a[0])*(v[1]-a[1])
                         - (b[1]-a[1])*(v[0]-a[0]))
                if cross > 0:
                    break
                out.pop()
            out.append(v)
        return out[:-1]
    return chain(p) + chain(reversed(p))


def slice_hull(points, affine):
    """Generate the hull cut by affine <= 0, including all crossing chords."""
    rows = [(p, affine(p)) for p in points]
    out = [p for p,f in rows if f <= 0]
    for p, fp in rows:
        if fp >= 0:
            continue
        for q, fq in rows:
            if fq <= 0:
                continue
            out.append(tuple(Fraction(fq*x - fp*y, fq - fp) for x,y in zip(p,q)))
    return out


@cache
def distance_rule(differences, cuts):
    # The difference of two independent weighted averages runs through
    # exactly the convex hull of all nine corner differences.
    points = hull(differences)
    for sign, t, s, a, b in cuts:
        points = hull(slice_hull(points,lambda d: sign*(a*d[t] + b*d[s]) - a))
    return all(norm(d) <= 2 for d in points)


@cache
def pair_rule(differences, a, b, larger):
    # Lift the differences by the sum of the two weights. In the 9 corner
    # pairs the extra coordinate is 0, 1 or 2. Intersect with the negation
    # of the proposed strict comparison against 1.
    lifted = [(*differences[3*i+j], int(i==a) + int(j==b))
              for i,j in product(AXES,repeat=2)]
    bad = slice_hull(lifted,lambda v: (v[3]-1) if larger else (1-v[3]))
    return all(norm(v[:3]) <= 2 for v in bad)


@cache
def differences(k, i, j):
    return tuple(minus(p,q) for p,q in product(corners(k,i),corners(k,j)))


@cache
def validate_clause(k, terms):
    """All negated alternatives imply squared coordinate distance <= 2."""
    check(k in (5,6) and terms, 'missing clause')
    i,j = terms[0][1:3]
    check(i != j and 0 <= i < k*k and 0 <= j < k*k, 'bad cell pair')
    ds = differences(k,i,j)
    cuts = []
    for term in terms:
        kind,l,r,t,*rest = term
        check({l,r} == {i,j} and t in AXES, 'inconsistent indices')
        if kind == 'turn':
            check(len(terms)==1 and len(rest)==1 and rest[0] in AXES, 'bad turn')
            check(pair_rule(ds,t,rest[0],False), ('false turn',k,terms))
            return
        if kind == 'axis':
            check(not rest, 'bad axis')
            s,a,b = 0,1,0
        else:
            check(kind in ('cut','sharp') and len(rest)==1 and rest[0] in AXES,
                  'unknown distance test')
            s = rest[0]
            a,b = (4,1) if kind == 'cut' else (15,4)
        cuts.append((1 if l==i else -1,t,s,a,b))
    check(distance_rule(ds,tuple(cuts)),('false clause',k,terms))


def constructions():
    for k in (5,6):
        check(len(labels(k)) == k*k, 'wrong subdivision size')
        for i in range(k*k):
            check(all(min(x)>=0 and sum(x)==k for x in corners(k,i)), 'outside triangle')
            check(max(map(norm,differences(k,i,i)))==2, 'invalid cell diameter')
    # Explicit planar lattice coordinates (x/2, y*sqrt(3)/2).
    centers = [(2*i+j, j) for j in range(7) for i in range(7-j) if i+j]
    check(len(centers)==27 and all(y>=0 and y<=x<=12-y for x,y in centers),
          'construction does not fit')
    check(min((x-u)**2 + 3*(y-v)**2 for (x,y),(u,v) in combinations(centers,2))==4,
          'construction separation failed')


@cache
def order_arcs():
    # 6*i+2*a is m_ia. Toggling its last bit gives 1-m_ia.
    # An arrow means <=. Every intercell arrow is strict. Arrows internal
    # to one cell can only go from a weight to a complement, so any
    # directed cycle contains a strict arrow.
    out = []
    for i in range(36):
        for a,b in product(AXES, repeat=2):
            if a!=b:
                out.append((i,i,6*i+2*a,6*i+2*b+1))
    for i,j in combinations(range(36),2):
        ds = differences(6,i,j)
        if min(map(norm,ds))>2:
            continue
        for a,b in product(AXES,repeat=2):
            x,y = 6*i+2*a,6*j+2*b
            if pair_rule(ds,a,b,True):
                out.extend([(i,j,x+1,y),(i,j,y+1,x)])
            if pair_rule(ds,a,b,False):
                out.extend([(i,j,x,y+1),(i,j,y,x+1)])
    return out


def prove_cycle(mask):
    check(type(mask) is int and 0 < mask < 1<<36, 'bad cycle mask')
    cells = tuple(i for i in range(36) if (mask>>i)&1)
    graph = [[] for _ in range(216)]
    for i,j,u,v in order_arcs():
        if mask>>i & 1 and mask>>j & 1:
            graph[u].append(v)
    # Detect a directed cycle by a back edge along a DFS stack.
    state = bytearray(len(graph))
    def visit(v):
        if state[v]:
            return state[v] == 1
        state[v] = 1
        for w in graph[v]:
            if visit(w):
                return True
        state[v] = 2
        return False
    check(any(visit(v) for v in range(len(graph))), ('no order obstruction',cells))
    return 6,cells
