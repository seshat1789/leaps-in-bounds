"""An irreducibility check by reduction modulo a prime."""
from polynomial import equation,need
from math import isqrt


def trim(f):
    while f and not f[-1]:f.pop()
    return f


def remainder(a,b,p):
    a=trim(a[:])
    inv=pow(b[-1],-1,p)
    while len(a)>=len(b):
        c=a[-1]*inv%p
        o=len(a)-len(b)
        for k,t in enumerate(b):
            a[k+o]=(a[k+o]-t*c)%p
        trim(a)
    return a


def prime(p):
    return p>=2 and all(p%q for q in range(2,isqrt(p)+1))


def irreducible(c,p):
    need(prime(p),'modulus')
    f=[q%p for q in c]
    if not f[-1]:return False
    def times(a,b):
        v=[0]*(len(a)+len(b))
        for i,x in enumerate(a):
            for j,y in enumerate(b):
                v[i+j]=(v[i+j]+x*y)%p
        return remainder(v,f,p)
    def frobenius(v):
        n=p
        u=[1]
        while n:
            if n&1:u=times(u,v)
            v=times(v,v);n>>=1
        return u
    x=[0,1]
    # Any reducible polynomial has an irreducible divisor of degree
    # at most half its degree. A degree-j divisor divides X^(p^j)-X.
    for j in range(1,(len(c)-1)//2+1):
        x=frobenius(x)
        h=x+[0,0]
        h[1]=(h[1]-1)%p
        a,b=f,trim(h)
        while b:a,b=b,remainder(a,b,p)
        if len(a)>1:return False
    return True


if __name__=='__main__':
    c=equation()
    need(irreducible(c,43) and len(c)==11,'degree check')
    print('{"degree":10,"prime":43}')
