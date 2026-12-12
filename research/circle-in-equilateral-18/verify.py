"""Exact verifier for 18 separated points. Run python verify.py, no dependencies."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import json
import lzma

from local_check import certified, check, R, S, V, RAD

HERE = Path(__file__).parent
CELLS = [(i,j,n-i-j) for n in (4,3) for i in range(n+1) for j in range(n+1-i)]
CORNERS = (0,4,14)
WT = 1 << 64
ALL = (1 << 25)-1
C = Counter()


def initial(i):
    low = tuple(R*x for x in CELLS[i])
    if i in CORNERS:
        return tuple(S if x==4 else 0 for x in CELLS[i])*2
    return low+tuple(x+R for x in low)


def norm(p):
    # Intersect the coordinate intervals with the plane of sum S.
    lo,hi = S-sum(p[3:]),S-sum(p[:3])
    q = tuple(max(p[i],lo+p[i+3]) for i in range(3))+tuple(min(p[i+3],hi+p[i]) for i in range(3))
    check(all(0<=q[i]<=q[i+3]<=S for i in range(3)), 'empty bound')
    return q


def clip(p,k,t):
    # As a single endpoint changes only the two opposite endpoints can tighten.
    q=list(p)
    q[k]=t
    i,j=(k+1)%3,(k+2)%3
    if k<3:
        q[i+3]=min(q[i+3],S-q[j]-t)
        q[j+3]=min(q[j+3],S-q[i]-t)
    else:
        q[i]=max(q[i],S-q[j+3]-t)
        q[j]=max(q[j],S-q[i+3]-t)
    return tuple(q)


def far(a,b):
    return a*a+b*b-a*b>V


def refute(u,v):
    # Six possible choices of largest and smallest coordinate difference.
    a,b,c=u[3]-v[0],u[4]-v[1],u[5]-v[2]
    d,e,f=v[3]-u[0],v[4]-u[1],v[5]-u[2]
    check(not (far(a,e) or far(a,f) or far(b,d) or far(b,f) or far(c,d) or far(c,e)), 'distance',u,v)


def valid_row(p,q,a,b,c):
    # A polygon containing all possible differences (X,Y,-X-Y).
    # All rows below have the form rX+sY <= t. Add the denied halfspace.
    lines=[(1,0,p[3]-q[0]),(-1,0,q[3]-p[0]),
           (0,1,p[4]-q[1]),(0,-1,q[4]-p[1]),
           (-1,-1,p[5]-q[2]),(1,1,q[5]-p[2]),(a,b,c)]
    bad=False
    for (r,s,t),(u,v,w) in combinations(lines,2):
        d=r*v-s*u
        if d==0: continue
        x,y=t*v-s*w,r*w-t*u
        if d<0: d,x,y=-d,-x,-y
        if any(m*x+n*y>e*d for m,n,e in lines): continue
        if x*x+x*y+y*y>V*d*d:
            bad=True
    # Sufficient even in point or segment degeneracies. An empty slice is fine.
    check(not bad,'invalid supporting inequality',a,b,c,p,q)


def maximize(box,f):
    # Subtract the median coefficient. One remaining coefficient is >=0
    # and one <=0, so use the corresponding upper and lower bounds.
    (a,i),(b,j),(c,k)=sorted((x,t) for t,x in enumerate(f))
    return (a-b)*box[i]+S*b+(c-b)*box[k+3]


def batch(boxes,op):
    check(len(op)==2 and all(type(x) is list and x for x in op),'batch')
    rows,testing=op
    C['LP rounds']+=1
    C['support rows']+=len(rows)
    for row in rows:
        check(type(row) is list and len(row)==5 and all(type(x) is int for x in row),'row data')
        i,j,a,b,c=row
        check(i in boxes and j in boxes and i!=j,'row labels')
        valid_row(boxes[i],boxes[j],a,b,c)
    out={}
    for test in testing:
        check(type(test) is list and len(test)==2,'objective')
        target,pairs=test
        check(type(target) is int and type(pairs) is list,'bound data')
        coeff={i:[0,0,0] for i in boxes}
        value=0
        C['multipliers']+=len(pairs)
        for t in pairs:
            check(type(t) is list and len(t)==2 and all(type(x) is int for x in t),'multiplier data')
            h,m=t
            check(0<=h<len(rows) and m>=0,'multiplier')
            i,j,a,b,c=rows[h]
            coeff[i][0]+=a*m
            coeff[i][1]+=b*m
            coeff[j][0]-=a*m
            coeff[j][1]-=b*m
            value-=c*m
        if target!=-1:
            v,k=divmod(target,6)
            check(v in boxes,'unknown target')
            coeff[v][k%3]+=WT if k>=3 else -WT
        value+=sum(maximize(boxes[l],f) for l,f in coeff.items() if any(f))
        if target==-1:
            check(len(testing)==1 and value<0,'failed infeasibility test',value)
            C['LP leaves']+=1
            return True
        C['LP bounds']+=1
        # The centers are real. Round upper bounds up, lower bounds down.
        t=out.setdefault(v,list(boxes[v]))
        if k>=3:
            t[k]=min(t[k],-((-value)//WT))
        else:
            t[k]=max(t[k],(-value)//WT)
    for v,p in out.items(): boxes[v]=norm(p)
    return False


def branch(data,index,boxes,zones):
    while index<len(data):
        w=data[index]
        index+=1
        if type(w) is list:
            if batch(boxes,w): return index
            continue
        check(type(w) is int and 0<=w<1<<42,'word')
        tag=w>>37
        t=w&536870911
        if tag<25:
            i,j,k=tag,(w>>32)&31,(w>>29)&7
            check(i!=j and i in boxes and j in boxes and k<6,'trim')
            p=boxes[i]
            check(p[k%3]<=t<=p[k%3+3],'trim range')
            refute(clip(p,(k+3)%6,t),boxes[j])
            boxes[i]=clip(p,k,t)
            C['trims']+=1
        elif tag==25:
            i,j=(w>>5)&31,w&31
            check((w&0x1fffffffff)<1024 and i!=j and i in boxes and j in boxes,'pair')
            refute(boxes[i],boxes[j])
            C['pair leaves']+=1
            return index
        elif tag==26:
            i,k=(w>>31)&31,(w>>29)&3
            check(w&(1<<36)==0 and i in boxes and k<3,'split')
            p=boxes[i]
            check(p[k]<t<p[k+3],'split range')
            above=boxes.copy()
            above[i]=clip(p,k,t)
            boxes[i]=clip(p,k+3,t)
            C['splits']+=1
            index=branch(data,index,above,zones)
        else:
            z=w&0x1fffffffff
            check(tag==27 and z<len(zones),'local tag')
            for i,(label,point) in zones[z]['cells'].items():
                h=max(0,RAD[label]-1)
                check(i in boxes and all(point[k]-h<=boxes[i][k] and boxes[i][k+3]<=point[k]+h
                                         for k in range(3)),'outside local box',z,i)
            C['local leaves']+=1
            return index
    raise ValueError('incomplete proof')


def tree(record,zones):
    check(type(record) is list and len(record)==2,'record')
    mask,ops=record
    check(type(mask) is int and 0<mask<=ALL and type(ops) is list,'mask')
    boxes={i:initial(i) for i in range(25) if mask>>i&1}
    check(all(i in boxes for i in CORNERS),'corners')
    check(branch(ops,0,boxes,zones)==len(ops),'trailing operations')
    C['trees']+=1
    C['operations']+=len(ops)
    return mask


def cover(masks):
    # Bit j of avoid[i] is set if obstruction j does not require label i.
    supports=set()
    for perm in permutations(range(3)):
        bits=[1<<CELLS.index(tuple(c[k] for k in perm)) for c in CELLS]
        for m in masks:
            supports.add(sum(bits[i] for i in range(25) if (m>>i)&1))
    C['symmetry images']=len(supports)
    avoid=[]
    for i in range(25):
        seq=bytearray((len(supports)+7)//8)
        for j,m in enumerate(supports):
            if not ((m>>i)&1): seq[j//8]|=1<<(j%8)
        avoid.append(int.from_bytes(seq,'little'))
    for a,b,c,d,e,f,g in combinations([i for i in range(25) if i not in CORNERS],7):
        check(avoid[a]&avoid[b]&avoid[c]&avoid[d]&avoid[e]&avoid[f]&avoid[g], 'uncovered',a,b,c,d,e,f,g)
        C['occupancies']+=1
    check(C['occupancies']==170544,'count')


def main():
    C.clear()
    core,local=certified()
    zones=core['reference_shapes']
    masks=set()
    with lzma.open(HERE/'cover.json.xz','rt',encoding='utf-8') as stream:
        for i,line in enumerate(stream,1):
            try: masks.add(tree(json.loads(line),zones))
            except Exception as e: raise ValueError(('failed at line',i)) from e
    cover(masks)
    print(json.dumps(dict(local=local,global_checks=C),indent=2,sort_keys=True))


if __name__=='__main__':
    main()
