"""Replay the sixteen-point global and local certificates with stdlib Python.

python independent.py [cover.json.xz] [weights.json]

In the normalized triangle the three nonnegative coordinates sum to S.
At least the conjectured separation gives squared triple distance >=2*rho².
At each 60-degree vertex the region of ordinary distance <rho contains at
most one point by the cosine rule. Delete these at most three points, keep
any thirteen, and add the three mutually separated vertices. The closed
triangular tiling covers the sum plane. Each cell has squared triple
diameter 2R², so any choice of one label per point yields distinct labels.
See PROOF.md for reversal of the vertex replacement in the equality case.
"""
import json
import lzma
import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path

from fractions import Fraction

import alternate


R, S = 65536, 327680
V = 5020197434
Q = 1 << 36
SCALE = 10**8
UNIT = 10**17
SLACK = 920000
FIGURE = range(15)
FREE = range(3,15)
AXES = range(3)
CELLS = range(25)
LABEL = [(a,b,n-a-b) for n in (4,3) for a in range(n+1) for b in range(n+1-a)]
CORNERS = (0,4,14)
FIXED = sum(1<<i for i in CORNERS)
OTHERS = [i for i in CELLS if i not in CORNERS]
PERMS = list(permutations(AXES))
SYMMETRIES = [tuple(LABEL.index(tuple(u[t] for t in p)) for u in LABEL) for p in PERMS]
STATS = Counter()


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def integer(x):
    return type(x) is int


def array(x,n):
    return type(x) is list and len(x)==n


def initial(i):
    if i in CORNERS:
        point=tuple(S if x else 0 for x in LABEL[i])
        return point+point
    floor=tuple(R*x for x in LABEL[i])
    return floor+tuple(x+R for x in floor)


def normalize(box):
    a,b=box[:3],box[3:]
    return (tuple(max(a[i],S-sum(b)+b[i]) for i in AXES)
            +tuple(min(b[i],S-sum(a)+a[i]) for i in AXES))


def half(box, face, value):
    cut=list(box)
    cut[face]=(max if face<3 else min)(cut[face],value)
    return normalize(cut)


@lru_cache(maxsize=16384)
def vertices(box):
    result=set()
    for i,j in combinations(AXES,2):
        for u,v in product((box[i],box[i+3]),(box[j],box[j+3])):
            p=[0,0,0]
            p[i],p[j],p[3-i-j]=u,v,S-u-v
            if all(box[a]<=p[a]<=box[a+3] for a in AXES):
                result.add(tuple(p))
    return tuple(sorted(result))


def feasible(box):
    return all(box[i]<=box[i+3] for i in AXES) and sum(box[:3])<=S<=sum(box[3:])


@lru_cache(maxsize=32768)
def close(a,b):
    # The maximum of squared distance on a nonempty product of polygons
    # occurs at a pair of vertices. An empty half is vacuously impossible.
    for x,y,z in vertices(a):
        for u,v,w in vertices(b):
            check((x-u)**2+(y-v)**2+(z-w)**2<=2*V,("failed exclusion",a,b))


def turn(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


@lru_cache(maxsize=8192)
def differences(a,b):
    """Convex hull of ALL vertex differences, projected onto the first two axes."""
    data=sorted({(x-u,y-v) for x,y,_ in vertices(a) for u,v,_ in vertices(b)})
    if len(data)<3:
        return tuple(data)
    def chain(order):
        edge=[]
        for p in order:
            while len(edge)>1 and turn(edge[-2],edge[-1],p)<=0:
                edge.pop()
            edge.append(p)
        return edge
    return tuple(chain(data)[:-1]+chain(reversed(data))[:-1])


def distance_ok(x,y,den=1):
    return x*x+y*y+(x+y)**2 <= 2*V*den*den


@lru_cache(maxsize=32768)
def certify_row(left,right,a,b,c):
    pts=differences(left,right)
    values=[a*x+b*y-c for x,y in pts]
    if not any(t<0 for t in values):
        return  # the proposed weak inequality already holds throughout
    # Clip the difference hull at a*x+b*y=c. Its retained vertices are
    # original vertices on the forbidden side and crossings of hull edges.
    # Rational crossings are kept homogeneous; no outward rounding occurs.
    for k,((x,y),t) in enumerate(zip(pts,values)):
        if t<=0:
            check(distance_ok(x,y),("invalid LP row at vertex",a,b,c,x,y))
        u,v=pts[k-1]
        old=values[k-1]
        if (t<0<old) or (old<0<t):
            den=old-t
            check(distance_ok(old*x-t*u,old*y-t*v,den),("invalid LP row at crossing",a,b,c))


def lp_operation(op,state):
    check(array(op,2),"LP record length")
    rows,instructions=op
    check(type(rows) is list and type(instructions) is list and instructions,"bad LP tables")
    for row in rows:
        check(array(row,5) and all(map(integer,row)),("bad LP row",row))
        i,j,a,b,c=row
        check(i in state and j in state and i!=j,("bad LP cells",row))
        certify_row(state[i],state[j],a,b,c)
    # Each objective uses the unmodified snapshot, including the two
    # uneliminated axes and the third one S-x-y with its constant term.
    empty=any(not feasible(box) for box in state.values())
    changes={}
    for ins in instructions:
        check(array(ins,2),"bad LP instruction")
        target,weights=ins
        check(integer(target) and type(weights) is list,"bad LP objective")
        co={i:[0,0,0] for i in state}
        const=0
        if target==-1:
            check(len(instructions)==1,"refutation mixed with bounds")
        else:
            i,face=divmod(target,6)
            check(i in state,("objective outside support",target))
            co[i][face%3]=(-Q if face<3 else Q)
        for pair in weights:
            check(array(pair,2) and all(map(integer,pair)),("bad LP weight",pair))
            n,w=pair
            check(0<=n<len(rows) and w>=0,("invalid LP multiplier",pair))
            i,j,a,b,c=rows[n]
            co[i][0]+=w*a; co[i][1]+=w*b
            co[j][0]-=w*a; co[j][1]-=w*b
            const-=w*c
        if empty:
            if target==-1:
                return True
            continue
        maximum=const
        for i,(a,b,c) in co.items():
            if a or b or c:
                maximum+=max(a*x+b*y+c*z for x,y,z in vertices(state[i]))
        if target==-1:
            check(maximum<0,("invalid LP refutation",maximum))
            return True
        upper=-((-maximum)//Q)
        i,face=divmod(target,6)
        bounds=changes.setdefault(i,list(state[i]))
        if face<3:
            bounds[face]=max(bounds[face],-upper)
        else:
            bounds[face]=min(bounds[face],upper)
    for i,box in changes.items():
        state[i]=normalize(box)
    return False


def replay(mask,stream,shapes):
    check(type(stream) is list and stream,"missing proof stream")
    pending=[{i:initial(i) for i in CELLS if mask & (1<<i)}]
    for pos,word in enumerate(stream):
        check(pending,("trailing operations",pos))
        state=pending[-1]
        if type(word) is list:
            ended=lp_operation(word,state)
            STATS["lp_refutations" if ended else "lp_updates"]+=1
            if ended:
                pending.pop()
            continue
        check(integer(word) and 0<=word<2**32,("invalid word",pos,word))
        tag=word>>27
        if tag<25:
            i,j,face,t=tag,(word>>22)&31,(word>>19)&7,word&0x7ffff
            check(i in state and j in state and i!=j and face<6 and t<=S,("bad trim",word))
            old=state[i]
            close(half(old,(face+3)%6,t),state[j])
            state[i]=half(old,face,t)
            STATS["trims"]+=1
        elif tag==25:
            i,j=(word>>5)&31,word&31
            check(word&0x07fffc00==0 and i in state and j in state and i!=j,("bad pair",word))
            close(state[i],state[j])
            pending.pop()
            STATS["pair_leaves"]+=1
        elif tag==26:
            i,k,t=(word>>21)&31,(word>>19)&3,word&0x7ffff
            check(word&(1<<26)==0 and i in state and k<3 and t<=S,("bad fork",word))
            old=state[i]
            lower=state.copy()
            lower[i]=half(old,k,t)
            state[i]=half(old,k+3,t)
            pending.append(lower)
            STATS["forks"]+=1
        elif tag==27:
            z=word&0x07ffffff
            check(z<len(shapes),("unknown local case",z))
            for i,(label,point) in shapes[z]["cells"].items():
                check(i in state,("missing local cell",i,z))
                box=state[i]
                for t,n in enumerate(point):
                    err=max(n-box[t],box[t+3]-n)
                    check(err<=(0 if label<3 else 149),("unproved neighborhood",i,t,z,err))
                    STATS["largest_local_error"]=max(STATS["largest_local_error"],err)
            pending.pop()
            STATS[f"local_{z}"]+=1
        else:
            raise ValueError(("unknown opcode",word))
    check(not pending,("unclosed preorder branches",len(pending)))


def coverage(masks):
    # Truth table on the 22 optional cells. Each bitwise expansion marks
    # the supersets obtained by adding that dimension's cell.
    n=len(OTHERS)
    size=1<<n
    table=bytearray(size//8)
    for m in masks:
        ix=sum(((m>>i)&1)<<j for j,i in enumerate(OTHERS))
        table[ix//8]|=1<<(ix%8)
    flags=int.from_bytes(table,"little")
    for j in range(n):
        width=1<<j
        if width<8:
            pattern=bytes([sum(1<<i for i in range(8) if i & width)])*len(table)
        else:
            halfbytes=width//8
            pattern=(bytes(halfbytes)+b"\xff"*halfbytes)*(size//(2*width))
        flags|=(flags<<width)&int.from_bytes(pattern,"little")
    table=flags.to_bytes(len(table),"little")
    total=0
    for missing in combinations(range(n),9):
        ix=size-1-sum(1<<j for j in missing)
        check(table[ix//8] & (1<<(ix%8)),("uncovered absent cells",tuple(OTHERS[j] for j in missing)))
        total+=1
    check(total==comb(22,9)==497420,"wrong occupancy count")
    return total


def local_bounds(core,weights):
    """The free sixteenth site's displacement is outside this subsystem.

    With D=max absolute displacement among the twelve movable rigid sites,
    the local endpoint checks ensure D<150. For a contact, its displacement
    difference has sum zero and all three components have absolute value ≤2D,
    hence squared norm ≤8D². Expanding the squared separation inequality,
    rounding the reference contact coefficients and using rho>R therefore
    gives the lower bound -SLACK*D on its integral linear form. Equality
    in the separation inequality is allowed. Active wall forms are ≥0.
    """
    check(4*SCALE*150+6*R<SLACK*R,"unjustified rounding or quadratic slack")
    edges=core["contacts"]
    check(isinstance(edges,list) and len(edges)==20,"expected 20 contacts")
    pairs=[]
    for edge in edges:
        check(isinstance(edge,(tuple,list)) and len(edge)==3,"malformed contact")
        i,j,v=edge
        check(integer(i) and integer(j) and 0<=i<j<15 and
              isinstance(v,(tuple,list)) and len(v)==3 and all(map(integer,v)),
              ("contact order or coefficients",edge))
        pairs.append((i,j))
    check(pairs==sorted(set(pairs)),"unsorted or duplicate contacts")
    check(all(any(i in pair and any(j in FREE for j in pair) for pair in pairs)
              for i in range(3)),"corner without a retained contact")
    check(any(i in FREE and j in FREE for i,j in pairs),"no free-free contact")
    axes=core["wall_axes"]
    check(set(axes)==set(FIGURE),"wall site keys")
    walls=[]
    for i in FIGURE:
        ts=axes[i]
        check(list(ts)==sorted(set(ts)) and all(integer(t) and t in AXES for t in ts),
              ("invalid wall axes",i))
        if i<3:
            check(len(ts)==2,("corner walls",i))
        else:
            walls.extend((i,t) for t in ts)
    check(len(walls)==7 and array(weights,72),"expected seven walls and 72 objectives")
    smallest=UNIT
    for nr,(i,t,sign) in enumerate(product(FREE,AXES,(-1,1))):
        row=weights[nr]
        check(array(row,27) and all(integer(w) and w>=0 for w in row),("weight row",nr))
        coeff=[[0,0,0] for _ in FIGURE]
        coeff[i][t]=sign*UNIT
        for w,(x,y,v) in zip(row,edges):
            for j,k in enumerate(v):
                coeff[x][j]+=w*k
                coeff[y][j]-=w*k
        for w,(x,j) in zip(row[20:],walls):
            coeff[x][j]+=w
        # The exact support function on triples of sum zero and sup norm D
        # is D*(max-min), seen by subtracting the median coefficient.
        residual=sum(max(coeff[j])-min(coeff[j]) for j in FREE)
        margin=UNIT-SLACK*sum(row[:20])-residual
        check(margin>0,("local dual cannot exclude D>0",i,t,sign,margin))
        smallest=min(smallest,margin)
    return smallest


def check_shapes(core):
    shapes=core["reference_shapes"]
    check([tuple(z["permutation"]) for z in shapes]==PERMS,"local permutation order")
    rounded=[]
    for z in shapes:
        cells=z["cells"]
        check(len(cells)==15 and set(cells)>=set(CORNERS) and
              all(integer(k) and k in CELLS for k in cells) and
              {i for i,_ in cells.values()}==set(FIGURE),"local indexing")
        for label,point in cells.values():
            check(integer(label) and isinstance(point,(list,tuple)) and len(point)==3
                  and all(integer(q) and 0<=q<=S for q in point),"rounded reference")
        for i in CORNERS:
            label,point=cells[i]
            check(label<3 and tuple(point)==initial(i)[:3],"local fixed corner")
        pts={tuple(point) for label,point in cells.values() if label in FREE}
        check(len(pts)==12,"collapsed nonvertex reference coordinates")
        rounded.append(pts)
    return shapes,rounded


def main():
    root=Path(__file__).parent
    path=Path(sys.argv[1]) if len(sys.argv)>1 else root/"cover.json.xz"
    weight_path=Path(sys.argv[2]) if len(sys.argv)>2 else root/"weights.json"
    cores=alternate.verify(R=R,scale=SCALE)
    check(len(cores)==2,"expected cores A and B")
    weights=json.loads(weight_path.read_text(encoding="utf-8"))
    check(array(weights,2),"expected two multiplier arrays")
    shapes,points,margins=[],[],[]
    for core,rows in zip(cores,weights):
        lo,hi=map(Fraction,core["center_triangle_side_interval"])
        check(1<lo<=hi and V*hi**2<S*S and R*R<=V,"uncertified metric threshold")
        check(core["contact_scale"]==SCALE and core["grid_sum"]==S
              and core["pairs_checked"]==120,"unexpected coordinate scale or pair count")
        margins.append(local_bounds(core,rows))
        ref,rounded=check_shapes(core)
        shapes.extend(ref)
        points.extend(rounded)
    # Exact coincidences imply equal nearest integers. Counting the rounded
    # triples (without cell or point labels) gives a safe upper bound.
    overlap=max(len(a & b) for a,b in combinations(points,2))
    check(overlap<=8,("excessive nonvertex template overlap",overlap))
    masks=set()
    with lzma.open(path,"rt",encoding="utf-8") as file:
        for line_num,line in enumerate(file,1):
            rec=json.loads(line)
            check(array(rec,2),("bad cover record",line_num))
            m,ops=rec
            check(integer(m) and 0<m<1<<25 and m&FIXED==FIXED,("bad mask",line_num,m))
            try:
                replay(m,ops,shapes)
            except ValueError as exc:
                raise ValueError(f"line {line_num}, mask {m}: {exc}") from exc
            for perm in SYMMETRIES:
                masks.add(sum(1<<perm[i] for i in CELLS if m&(1<<i)))
            STATS["records"]+=1
    total=coverage(masks)
    print(json.dumps(dict(STATS,occupancies=total,symmetric_masks=len(masks),
                          dual_margins=margins,largest_template_overlap=overlap,metric_floor=V),sort_keys=True))


if __name__=="__main__":
    main()
