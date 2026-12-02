"""Univariate finite-field polynomial arithmetic, coefficients in ascending order."""
def trim(x,p):
    y=[i%p for i in x]
    while y and y[-1]==0:y.pop()
    return tuple(y)
def plus(x,y,p,s=1):return trim([(x[i] if i<len(x) else 0)+s*(y[i] if i<len(y) else 0) for i in range(max(len(x),len(y)))],p)
def times(x,y,p):
    z=[0]*(len(x)+len(y))
    for i,a in enumerate(x):
        if a:
            for j,b in enumerate(y):z[i+j]+=a*b
    return trim(z,p)
def div(x,y,p):
    assert y
    if len(x)<len(y):return (),x
    d=[0]*(len(x)-len(y)+1);r=list(x);inv=pow(y[-1],-1,p)
    while len(r)>=len(y):
        j=len(r)-len(y);v=r[-1]*inv%p;d[j]=v
        for k,a in enumerate(y):r[j+k]=(r[j+k]-v*a)%p
        while r and not r[-1]:r.pop()
    return trim(d,p),tuple(r)
def gcd(x,y,p):
    while y:x,y=y,div(x,y,p)[1]
    return tuple(a*pow(x[-1],-1,p)%p for a in x) if x else ()
def cross(x,y,p):return tuple(plus(times(x[i-2],y[i-1],p),times(x[i-1],y[i-2],p),p,-1) for i in range(3))
def det(a,b,c,p):
    n=cross(a,b,p)
    return plus(plus(times(n[0],c[0],p),times(n[1],c[1],p),p),times(n[2],c[2],p),p)
