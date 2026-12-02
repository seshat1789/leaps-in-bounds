"""Exercise the exceptional three-bracket orbit on two integer 7-point examples."""
from itertools import combinations
def rot(p):x,y,t=p;return -y,x-y,t
def orbit(p):return [p,rot(p),rot(rot(p))]
def det(a,b,c):return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
def sign(d):return int(d>0)-int(d<0)
p=(1,2,0,4,5,3,6)
for height in (0,1,-1):
 V=orbit((1,0,height))+orbit((2,3,1))+[(0,0,1)]
 p3=lambda t:tuple(p[i] for i in t)
 def bracket(t):return sign(det(*(V[i] for i in t)))
 for x in range(6):
    y=p[x];z=p.index(x);R=set(range(7))-{x}
    old=R-{z};S=old-{y}
    a,b=next((a,b) for a,b in combinations(S,2) if bracket((x,a,b)))
    for xsign in (1,-1):
        def ch(t):return bracket(t)*(xsign if x in t else 1)
        # Work in the known-column gauge: old lift signs are +, normalize z->x to +.
        # Apply an extra x column flip if necessary; this returns the original columns.
        def norm(t):return ch(t)*(xsign if x in t else 1)
        u=(x,a,b);back=tuple(p.index(i) for i in u);forward=p3(u)
        assert set(back)<=R and set(forward)<=R
        s_x=norm(back)*norm(forward)
        assert s_x==1
    free=[]
    for t in combinations(range(7),3):
        q=t;known=False
        for j in range(3):
            assert bracket(q)==bracket(t)
            known|=x not in q;q=p3(q)
        if not known:free.append(set(t))
    assert free==[{x,y,z}]
 print('height',height,'exceptional bracket sign',bracket((0,1,2)))
