"""Independent exact replay for branch boxes, continuous points with sum S.

replay(mask, batches) starts from the fixed-corner boxes. Batches are
["trim", quadruples], ["lp", explicit_rows, indexed_objectives], or
["edges", edge_objectives]. Return the surviving boxes, or None on closure.
In an edge objective, weights refer to (i,j,w) and identify the canonical
secant of the two input boxes. Explicit rows can be arbitrary proposed cuts.
Each standalone step assumes its input boxes already enclose the branch.
"""
from functools import lru_cache
from itertools import product

from check22 import CORNERS, S, V, cut, initial_boxes, vertices, witness

WT = 1 << 36


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ints(values, count):
    return (isinstance(values, (tuple, list)) and len(values) == count
            and all(type(x) is int for x in values))


def boxes_copy(boxes):
    require(len(boxes) == 22 and all(type(i) is int and 0 <= i < 36 for i in boxes),
            "expected 22 board labels")
    initial = initial_boxes(sum(1 << i for i in boxes))
    result = {}
    for i, b in boxes.items():
        require(ints(b, 6), "malformed box")
        require(all(initial[i][k] <= b[k] <= b[k+3] <= initial[i][k+3]
                    for k in range(3)), "box outside assumed cell")
        b = tuple(b)
        require(vertices(b), "empty input box on sum plane")
        result[i] = b
    return result


def projected(b):
    pts = vertices(tuple(b))
    require(pts, "empty box requires an explicit terminal proof")
    axes = list(zip(*pts))
    return tuple(map(min, axes))+tuple(map(max, axes))


@lru_cache(maxsize=16384)
def valid_cut(left, right, ax, ay, rhs):
    """Bound Q on the difference polygon clipped by ax*x+ay*y <= rhs.

    All vertices of the uncut polygon are among pairwise vertex differences.
    New vertices occur where an edge crosses the clipping line. We include
    crossings of every chord between opposite strict sides, so no adjacency
    reconstruction or degeneracy assumptions are needed.
    """
    diffs = {(p[0]-q[0], p[1]-q[1]) for p, q in product(vertices(left), vertices(right))}
    inside, outside = [], []
    for x, y in diffs:
        slack = ax*x+ay*y-rhs
        if slack <= 0 and x*x+x*y+y*y > V:
            # A boundary point at distance > V does not invalidate a weak
            # cut when the entire polygon is on its allowed side.
            if slack < 0 or any(ax*a+ay*b < rhs for a,b in diffs):
                return False
        if slack < 0:
            inside.append((x, y, -slack))
        elif slack > 0:
            outside.append((x, y, slack))
    for x, y, a in inside:
        for u, v, b in outside:
            X, Y = b*x+a*u, b*y+a*v
            if X*X+X*Y+Y*Y > V*(a+b)**2:
                return False
    return True


def secant(boxes, i, j):
    require(i in boxes and j in boxes and i != j, "invalid edge")
    a, b = boxes[i], boxes[j]
    lo = [a[k]-b[k+3] for k in range(3)]
    hi = [a[k+3]-b[k] for k in range(3)]
    slopes = [l+h for l,h in zip(lo,hi)]
    return i,j,slopes[0]-slopes[2],slopes[1]-slopes[2],2*V+sum(l*h for l,h in zip(lo,hi))


def lp_step(boxes, rows, ops):
    b = boxes_copy(boxes)
    rows = list(rows)
    ops = list(ops)
    new = {i:list(p) for i,p in b.items()}
    seen = set()
    for target, weights in ops:
        require(type(target) is int and target not in seen, "malformed or duplicate target")
        seen.add(target)
        coeff = {i:[0,0,0] for i in b}
        const = 0
        if target != -1:
            site, k = divmod(target, 6)
            require(site in b and site not in CORNERS, "invalid endpoint target")
            coeff[site][k%3] = -WT if k < 3 else WT
        else:
            require(len(ops) == 1, "contradiction must stand alone")
        for item in weights:
            require(ints(item,2), "malformed row multiplier")
            row,w = item
            require(0 <= row < len(rows) and w > 0, "invalid row multiplier")
            require(ints(rows[row],5), "malformed secant row")
            i,j,ax,ay,rhs = rows[row]
            require(i != j and i in b and j in b, "invalid secant endpoints")
            require(valid_cut(b[i], b[j], ax, ay, rhs), "uncertified secant")
            for axis, slope in enumerate((ax,ay)):
                coeff[i][axis] += slope*w
                coeff[j][axis] -= slope*w
            const -= rhs*w
        # A linear functional on a section polygon attains its maximum at
        # a vertex. The boxes are a product when bounding this relaxation.
        upper = const + sum(max(sum(u*v for u,v in zip(c,p)) for p in vertices(b[i]))
                            for i,c in coeff.items() if any(c))
        if target == -1:
            require(upper < 0, "combination fails strict contradiction")
            return None
        # Bounds are on REAL sites. Outward rounding permits fractional sites.
        if k < 3:
            new[site][k] = max(new[site][k], (-upper)//WT)
        else:
            new[site][k] = min(new[site][k], -((-upper)//WT))
    return {i:projected(p) for i,p in new.items()}


def edge_step(boxes, ops):
    rows, indexed = [], []
    for target, weights in ops:
        group = []
        for item in weights:
            require(ints(item,3), "expected (i,j,w)")
            i,j,w = item
            group.append((len(rows), w))
            rows.append(secant(boxes,i,j))
        indexed.append((target,group))
    return lp_step(boxes,rows,indexed)


def trim_step(boxes, ops):
    b = boxes_copy(boxes)
    for op in ops:
        require(b is not None, "data after terminal pair")
        require(ints(op,4), "expected (i,j,k,t)")
        i,j,k,t = op
        require(i in b and j in b and i != j, "invalid trim pair")
        if k == 6:
            require(t == 0 and witness(b[i],b[j]) is None, "invalid terminal pair")
            b = None
        else:
            require(i not in CORNERS and 0 <= k < 6, "invalid face")
            p = b[i]
            require(p[k%3] <= t <= p[3+k%3] and t != p[k], "invalid trim threshold")
            discarded = cut(p,(k+3)%6,t)
            require(witness(discarded,b[j]) is None, "discarded slice admits a far pair")
            b[i] = cut(p,k,t)
    return b


def replay(mask, batches):
    boxes = boxes_copy(initial_boxes(mask))
    for item in batches:
        require(boxes is not None, "batch after contradiction")
        if len(item) == 2 and item[0] == "trim":
            boxes = trim_step(boxes,item[1])
        elif len(item) == 2 and item[0] == "edges":
            boxes = edge_step(boxes,item[1])
        elif len(item) == 3 and item[0] == "lp":
            boxes = lp_step(boxes,item[1],item[2])
        else:
            raise ValueError("invalid batch")
    return boxes
