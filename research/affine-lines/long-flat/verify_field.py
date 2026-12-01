"""Verify all determinant signs and, for quadratic witnesses, the Perles deletion."""
import itertools
ts=sorted(itertools.combinations(range(10),3),key=lambda t:t[::-1])
def product(z,t):
    a,b=z;c,d=t
    return a*c+5*b*d,a*d+b*c
def determinant_sign(ps):
    a=b=0
    for perm in itertools.permutations(range(3)):
        u,v=(-1)**sum(x>y for x,y in itertools.combinations(perm,2)),0
        for i,j in enumerate(perm):
            val=ps[i][j];u,v=product((u,v),(val,0) if isinstance(val,int) else val)
        a+=u;b+=v
    if a*b<0:return ((a>0)-(a<0))*((a*a>5*b*b)-(a*a<5*b*b))
    return (a+b>0)-(a+b<0)
def verify(r):
    pts=r['points']
    assert len(pts)==10 and all(len(p)==3 for p in pts)
    assert ''.join('0+-'[determinant_sign([pts[i] for i in t])] for t in ts)==r['word']
    if 'perles' in r:
        m=r['perles']['signMask'];image=r['perles']['image']
        assert len(set(image))==9 and set(image)<=set(range(10))
        assert ''.join('0+-'[determinant_sign([pts[image[i]] for i in t])*(-1)**sum(m>>i&1 for i in t)] for t in ts if t[2]<9)=='0000++++++++++++0++++++++++0--+----++++++++0-+0---+++0+++++++++++0++0--0+++++-++++++'

