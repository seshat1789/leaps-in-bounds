"""Replay global 17-disk obstructions (conditional on the local rigidity lemmas).

Usage: python independent.py certificate.json.gz   (plain JSON also accepted).
No search code, floating-point arithmetic, or third-party packages are used.
"""
import argparse
import gzip
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, isqrt
from pathlib import Path


R = 65536
S = 5 * R
AXES = range(3)
CELLS = range(25)
LABEL = [(a,b,n-a-b) for n in (4,3) for a in range(n+1) for b in range(n+1-a)]
CORNERS = (0,4,14)
FIXED = sum(1 << i for i in CORNERS)
OTHERS = [i for i in CELLS if i not in CORNERS]
PERMS = list(permutations(AXES))
SYMMETRIES = [tuple(LABEL.index(tuple(u[t] for t in p)) for u in LABEL) for p in PERMS]
STATS = Counter()


def require(test, detail):
    if not test:
        raise ValueError(detail)


# Arithmetic in Z[√3]; pairs (a,b) denote a+b√3.
def add(x,y):
    return x[0]+y[0],x[1]+y[1]


def mul(x,y):
    return x[0]*y[0]+3*x[1]*y[1],x[0]*y[1]+x[1]*y[0]


def scale(k,x):
    return k*x[0],k*x[1]


def compare_zero(q):
    a,b=q
    if a >= 0 and b >= 0:
        return int(a+b != 0)
    if a <= 0 and b <= 0:
        return -int(a+b != 0)
    difference = a*a-3*b*b
    return ((difference>0)-(difference<0)) * (1 if a>0 else -1)


def floor_surd_over(q, denom):
    a,b=q
    # Nonzero b makes |b|√3 irrational.
    r=isqrt(3*b*b)
    return (a + (r if b >= 0 else -r-1)) // denom


# Squared separation is strictly larger than 2*S²/L², L=3+√3.
# It suffices to show maximum squared distance ≤ 2*floor(S²/L²).
LIMIT = 2 * floor_surd_over((2*S*S,-S*S),6)


def start(i):
    if i in CORNERS:
        point=tuple(S if n==4 else 0 for n in LABEL[i])
        return point+point
    lo=tuple(R*n for n in LABEL[i])
    return lo+tuple(x+R for x in lo)


def half(box, face, value):
    bounds = list(box)
    bounds[face] = value
    lo,hi=bounds[:3],bounds[3:]
    # The exact coordinate extrema on a clipped sum plane give the
    # tightened representation, using all six original bounds at once.
    return (tuple(max(lo[t],S-sum(hi)+hi[t]) for t in AXES)
            + tuple(min(hi[t],S-sum(lo)+lo[t]) for t in AXES))


@lru_cache(maxsize=16384)
def vertices(box):
    points=set()
    for i,j in combinations(AXES,2):
        for u,v in product((box[i],box[i+3]),(box[j],box[j+3])):
            a=[0,0,0]
            a[i],a[j],a[3-i-j]=u,v,S-u-v
            if all(box[t]<=a[t]<=box[t+3] for t in AXES):
                points.add(tuple(a))
    require(points,("empty box after interior cut",box))
    return tuple(sorted(points))


@lru_cache(maxsize=32768)
def close(a,b):
    # Squared distance is convex on the product. Every polygon vertex
    # meets two independent faces of its box on the sum plane.
    for x,y,z in vertices(a):
        for u,v,w in vertices(b):
            require((x-u)**2+(y-v)**2+(z-w)**2<=LIMIT,("invalid pair exclusion",a,b))


def reference_shapes():
    """Fig. 2(a,b,c), Melissen–Schuur, Discrete Math. 145 (1995), 337–338.

    Cartesian origin is the base midpoint; record (2x,2y) by horizontal
    rows bottom-to-top, left-to-right. Diagram (a) omits its movable point.
    The listed changes from (c) to (b), then to (a), identify all rigid sites.
    Local IDs are 6*figure + coordinate permutation in lexicographic order.
    """
    L=(3,1)
    rows=[
        ((0,0),[(-3,-1),(-1,-1),(1,1),(3,1)]),
        ((1,0),[(-1,0),(1,0)]),
        ((0,1),[(-2,-1),(2,1)]),
        ((1,1),[(-2,0),(0,0),(2,0)]),
        ((3,1),[(-2,0),(0,0),(2,0)]),
        ((3,2),[(-1,0),(1,0)]),
        ((3,3),[(0,0)])]
    c=[(x,y) for y,xs in rows for x in xs]
    b=list(c)
    b[4]=((1,-1),(0,0))
    a=list(b)
    a[8]=((0,-1),(0,1))
    del a[11]
    shapes=[]
    for figure in (a,b,c):
        coords=[]
        for x,y in figure:
            gy=mul((0,1),y)
            # Six times the three unscaled sum-plane coordinates.
            raw=(scale(2,gy),add(scale(3,add(L,x)),scale(-1,gy)),
                 add(scale(3,add(L,scale(-1,x))),scale(-1,gy)))
            # Divide by 6*L and rationalize. Each resulting component is q/36.
            q=tuple(mul(t,(3,-1)) for t in raw)
            require(add(add(q[0],q[1]),q[2])==(36,0) and
                    all(compare_zero(t)>=0 for t in q),("invalid reference",q))
            coords.append(q)
        for p,q in combinations(coords,2):
            sq=(0,0)
            for u,v in zip(p,q):
                d=add(u,scale(-1,v))
                sq=add(sq,mul(d,d))
            require(compare_zero(add(sq,(-864,432)))>=0,"reference separation")
        for perm in PERMS:
            shape={}
            for q in coords:
                # z/36 is the desired grid coordinate, compared to faces
                # exactly before rounding. This also checks unique cell IDs.
                z=tuple(scale(S,q[t]) for t in perm)
                slots=[i for i in CELLS if all(
                    compare_zero(add(z[t],(-36*start(i)[t],0)))>=0 and
                    compare_zero(add(scale(-1,z[t]),(36*start(i)[t+3],0)))>=0 for t in AXES)]
                require(len(slots)==1 and slots[0] not in shape,("ambiguous reference slot",slots))
                nearest=tuple(floor_surd_over(add(w,(18,0)),36) for w in z)
                for n,w in zip(nearest,z):
                    require(compare_zero(add(w,(18-36*n,0)))>0 and
                            compare_zero(add(scale(-1,w),(18+36*n,0)))>0,"rounding tie")
                shape[slots[0]]=nearest
            shapes.append(shape)
    require(len(shapes)==18 and [len(d) for d in shapes]==[16]*6+[17]*12,"reference count")
    return shapes


def replay(mask, words, shapes):
    require(type(words) is list and words,"missing word stream")
    # Preorder stream. A fork schedules its upper child after its lower
    # child. A terminal consumes exactly one pending state.
    initial={i:start(i) for i in CELLS if mask & (1<<i)}
    pending=[initial]
    def active_pair(state,i,j):
        require(i in state and j in state and i!=j,("invalid selected pair",i,j))
    def interior(state,i,t,val):
        require(i in state and i not in CORNERS and t in AXES,("cut index",i,t))
        require(state[i][t]<val<state[i][t+3],("non-interior cut",i,t,val,state[i]))
    for offset,word in enumerate(words):
        require(type(word) is int and 0<=word<2**32,("invalid uint32",offset))
        require(pending,("trailing operations",offset))
        state=pending[-1]
        tag=word>>27
        if tag<25:
            i,j,face,val=tag,(word>>22)&31,(word>>19)&7,word&0x7ffff
            active_pair(state,i,j)
            require(face<6,("bad trim face",face))
            interior(state,i,face%3,val)
            old=state[i]
            close(half(old,(face+3)%6,val),state[j])
            state[i]=half(old,face,val)
            STATS["trims"]+=1
        elif tag==25:
            require(word & 0x07fffc00 == 0,("reserved pair bits",offset))
            i,j=(word>>5)&31,word&31
            active_pair(state,i,j)
            close(state[i],state[j])
            pending.pop()
            STATS["pair_leaves"]+=1
        elif tag==26:
            require(word & (1<<26) == 0,("reserved fork bit",offset))
            i,t,val=(word>>21)&31,(word>>19)&3,word&0x7ffff
            interior(state,i,t,val)
            old=state[i]
            child=state.copy()
            state[i]=half(old,t+3,val)
            child[i]=half(old,t,val)
            pending.append(child)
            STATS["forks"]+=1
        elif tag==27:
            local=word&0x07ffffff
            require(local<len(shapes),("unknown local configuration",local))
            for i,ref in shapes[local].items():
                require(i in state,("reference requires missing cell",local,i))
                bounds=state[i]
                for t,n in enumerate(ref):
                    err=max(n-bounds[t],bounds[t+3]-n)
                    require(err<=1699,("unproved neighborhood",local,i,t,err))
                    STATS["largest_local_error"]=max(STATS["largest_local_error"],err)
            pending.pop()
            STATS[f"local_{local}"]+=1
        else:
            raise ValueError(("unknown opcode",offset,tag))
    require(not pending,("truncated operation tree",len(pending)))


def covered(masks):
    # Compact away the three fixed corners. The truth table has 2^22 bits.
    # Starting with the certified subsets, take upward closure one optional
    # cell at a time; each shift adds that cell to previous true assignments.
    n=len(OTHERS)
    size=1<<n
    table=bytearray(size//8)
    for m in masks:
        idx=sum(((m>>i)&1)<<t for t,i in enumerate(OTHERS))
        table[idx//8] |= 1<<(idx%8)
    flags=int.from_bytes(table,"little")
    for axis in range(n):
        stride=1<<axis
        if stride<8:
            byte=sum(1<<j for j in range(8) if j & stride)
            pattern=bytes([byte])*len(table)
        else:
            h=stride//8
            pattern=(bytes(h)+b"\xff"*h)*(size//(2*stride))
        flags |= (flags<<stride) & int.from_bytes(pattern,"little")
    table=flags.to_bytes(len(table),"little")
    total=0
    for indices in combinations(range(n),14):
        idx=sum(1<<i for i in indices)
        require(table[idx//8] & (1<<(idx%8)),("uncovered live cells",CORNERS+tuple(OTHERS[t] for t in indices)))
        total+=1
    require(total==comb(22,14)==319770,"wrong occupancy count")
    return total


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate",type=Path)
    path=parser.parse_args().certificate
    with path.open("rb") as f:
        compressed=f.read(2)==b"\x1f\x8b"
    opener=gzip.open if compressed else open
    with opener(path,"rt",encoding="utf-8") as f:
        cert=json.load(f)
    require(type(cert) is list and cert,"empty certificate")
    shapes=reference_shapes()
    masks=set()
    for index,record in enumerate(cert):
        require(type(record) is list and len(record)==2,("bad record",index))
        m,ops=record
        require(type(m) is int and 0<m<1<<25 and m&FIXED==FIXED and
                m.bit_count()<=17,("invalid live mask",index,m))
        try:
            replay(m,ops,shapes)
        except ValueError as exc:
            raise ValueError(f"record {index}, mask {m}: {exc}") from exc
        for perm in SYMMETRIES:
            masks.add(sum(1<<perm[i] for i in CELLS if m & (1<<i)))
    total=covered(masks)
    print(json.dumps(dict(STATS,records=len(cert),symmetric_masks=len(masks),
                          occupancies=total,limit=LIMIT),sort_keys=True))


if __name__=="__main__":
    main()
