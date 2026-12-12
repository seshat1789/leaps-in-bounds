"""An independent existence proof in 31 variables for the 18a contact system.
Only standard-library rational arithmetic. No step depends on the accuracy
of the seed or convergence of Newton iteration. See PROOF.md for the norm
estimates and for the three redundant wall equations.
"""
from fractions import Fraction as F
from itertools import combinations,permutations

# Initial estimates in the two oblique coordinates, used only to center a box.
SEED = {
  1:(1997174811,5626634), 2:(1036013855,1040397705),
  4:(333352110,2790746150), 7:(0,3914844410),
  8:(1333352110,2790746150), 9:(3790757012,333306642),
  10:(3457450369,1457394040), 11:(2999976256,0),
  12:(2666669613,1124087398), 13:(0,1000000000),
  14:(2457450369,2457394040), 15:(1512052880,1713443576),
  16:(1000000000,0), 17:(1000000000,3914844410), 18:(0,2000000000)
}
FREE = sorted(SEED)
CONTACTS = [(1,2),(1,11),(1,16),(2,15),(2,18),(3,9),(4,7),(4,8),(4,18),
            (5,13),(5,16),(6,7),(6,17),(7,17),(8,14),(8,15),(8,17),
            (9,10),(9,11),(9,12),(10,12),(10,14),(11,12),(12,15),(13,16),(13,18)]
WALLS = [(7,0),(13,0),(18,0),(10,2),(14,2)]
N = 31
R = 67108864
S = 5*R
K = 10**8
DELTA = F(1,10**33)


def check(test,msg):
    if not test: raise ValueError(msg)


def points(x):
    L=x[-1]
    p={5:(0,0,L),6:(0,L,0),3:(L,0,0)}
    for j,i in enumerate(FREE):
        a,b=x[2*j:2*j+2]
        p[i]=(a,b,L-a-b)
    return p


def vec(p,i,j):
    return p[i][0]-p[j][0],p[i][1]-p[j][1]


def distance2(a,b):
    return a*a+b*b+a*b


def equations(x):
    p=points(x)
    return ([distance2(*vec(p,i,j))-1 for i,j in CONTACTS]+[p[i][k] for i,k in WALLS])


def derivative(x):
    # For equations of degree at most two this centered difference is exact.
    columns=[]
    for j in range(N):
        u=x[:];v=x[:]
        u[j]+=1;v[j]-=1
        columns.append([(a-b)*F(1,2) for a,b in zip(equations(u),equations(v))])
    return list(map(list,zip(*columns)))


def solve(A,rhs):
    t=[[F(a) for a in row+tail] for row,tail in zip(A,rhs)]
    for k in range(N):
        pivot=next((i for i in range(k,N) if t[i][k]),None)
        check(pivot is not None,'singular derivative')
        t[k],t[pivot]=t[pivot],t[k]
        lead=t[k][k]
        t[k]=[x/lead for x in t[k]]
        for i in range(N):
            if k!=i and t[i][k]:
                c=t[i][k]
                t[i]=[a-c*b for a,b in zip(t[i],t[k])]
    return [q[N:] for q in t]


def enclosure():
    x=[F(a,10**9) for i in FREE for a in SEED[i]]+[F(4914844410,10**9)]
    # Rounded rational updates are only proposals.
    scale=10**46
    for _ in range(4):
        h=solve(derivative(x),[[q] for q in equations(x)])
        x=[F(round(scale*(a-b[0])),scale) for a,b in zip(x,h)]

    J=derivative(x)
    rhs=[[int(i==j) for j in range(N)] for i in range(N)]
    B=solve(J,rhs)
    F0=equations(x)
    for i,r in enumerate(B):
        check([sum(a*b for a,b in zip(r,c) if b) for c in zip(*J)]==rhs[i],'inverse')
        correction=abs(sum(a*b for a,b in zip(r,F0)))
        weight=sum(abs(a) for a in r[:len(CONTACTS)])
        check(correction+12*DELTA**2*weight<DELTA,'self-map')
        check(24*DELTA*weight<1,'contraction')
    return x


def verify():
    mid=enclosure()
    L=mid[-1]
    p=points(mid)
    D=DELTA
    check(2<L-D<L+D<5,'side')
    check(sorted(p)==list(range(1,19)) and len(CONTACTS)+len(WALLS)==N,'sites')
    # In these oblique coordinates clockwise 60 degrees sends (a,b)
    # to (-b,a+b). Its determinant with (a,b) is positive. All four
    # orientation tests below apply to equilateral triangles.
    for i,j,k,s in [(5,13,16,-1),(6,7,17,1),(9,10,12,1),(9,12,11,1)]:
        check(all(tuple(sorted(pair)) in CONTACTS for pair in combinations((i,j,k),2)),'triangle')
        a,b=vec(p,j,i);c,d=vec(p,k,i)
        check(s*(a*d-b*c)>2*D*(abs(a)+abs(b)+abs(c)+abs(d))+8*D**2,'orientation')
    # With u=10-9 and 3-10=(q,-q) one gets u_y-u_x=q from the
    # two unit lengths to 9, since q>0. Two clockwise turns give
    # (11-9)_y=u_x, proving y_11=0. The turns at 5 and 6 give the
    # two remaining wall identities.
    check(p[10][1]>D and p[13][1]>D and p[6][1]-p[7][1]>2*D,'order')
    active={(3,1),(3,2),(5,0),(5,1),(6,0),(6,2),(16,1),(17,2),(11,1)}|set(WALLS)
    walls={i:[] for i in p}
    for i,coords in p.items():
        for k,w in enumerate(coords):
            if (i,k) in active:
                check(abs(w)<=3*D,'inconsistent wall')
                walls[i].append(k)
            else:
                check(w>3*D,'unsettled wall')
    contacts=[]
    for i,j in combinations(sorted(p),2):
        a,b=vec(p,i,j)
        val=distance2(a,b)-1
        err=6*D*(abs(a)+abs(b))+12*D**2
        if (i,j) in CONTACTS:
            check(abs(val)<=err,'contact residual')
            c=[]
            for w,v in zip(p[i],p[j]):
                y=K*(w-v)
                k=round(y)
                check(abs(y-k)+6*K*D<F(1,2),'contact rounding')
                c.append(k)
            contacts.append([i,j,c])
        else:
            check(val>err,('noncontact',i,j))
    check(len(contacts)==26,'pairs')
    labels=[(a,b,n-a-b) for n in (4,3) for a in range(n+1) for b in range(n+1-a)]
    shapes=[]
    for perm in permutations(range(3)):
        cells={}
        for i,coords in p.items():
            pos=[];c=[]
            for t in perm:
                if i in (3,5,6):
                    q=0 if t in walls[i] else S
                    c.append(0 if not q else 4)
                elif t in walls[i]:
                    q=0;c.append(0)
                else:
                    lo=S*(coords[t]-3*D)/(L+D)
                    hi=S*(coords[t]+3*D)/(L-D)
                    q=round(lo)
                    check(abs(q-lo)<F(1,2) and abs(q-hi)<F(1,2),'grid rounding')
                    check(lo//R==hi//R and lo%R>0,'cell')
                    c.append(lo//R)
                pos.append(q)
            ix=labels.index(tuple(c))
            check(ix not in cells,'occupied twice')
            cells[ix]=[i,pos]
        shapes.append(dict(permutation=perm,cells=cells))
    return dict(center_triangle_side_interval=[str(L-D),str(L+D)],wall_axes=walls,
                contacts=contacts,reference_shapes=shapes,grid_sum=S,contact_scale=K,pairs_checked=153)


if __name__=='__main__':
    data=verify()
    print(data['center_triangle_side_interval'])
