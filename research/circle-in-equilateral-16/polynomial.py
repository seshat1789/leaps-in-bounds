"""An integer polynomial and an exact isolating interval for the common side."""
from alternate import Poly,var,construct,norm,verify,need,F
from functools import reduce
from math import gcd,lcm,comb


def equation():
    roots=[]
    def rad(x):
        roots.append(x)
        return Poly({var(len(roots)):1})
    _,(sites,_)=construct(Poly({var(0):1}),rad)
    f=norm(sites[6],sites[10])-1
    # In each quadratic extension reduce to A+B sqrt(r). The next
    # expression A²-r B² must vanish whenever the previous one does.
    for i,r in reversed(list(enumerate(roots,1))):
        x=[Poly({}),Poly({})]
        for m,v in f.data.items():
            n=list(m);k=n[i];n[i]=0
            term=Poly({tuple(n):v})
            for _ in range(k//2):
                term=term*r
            x[k%2]=x[k%2]+term
        f=x[0]*x[0]-r*x[1]*x[1]
    need(all(not any(m[1:]) for m in f.data),'remaining radical')
    coeff=[f.data.get(var(0,k),F(0)) for k in range(max(m[0] for m in f.data)+1)]
    denom=lcm(*(c.denominator for c in coeff))
    numer=[int(c*denom) for c in coeff]
    d=reduce(gcd,numer)
    if numer[-1]<0:d=-d
    return [c//d for c in numer]


def shift(c,x):
    return [sum(c[k]*comb(k,i)*x**(k-i) for k in range(i,len(c))) for i in range(len(c))]


def check_interval(c,lo,hi):
    # Taylor coefficients about lo. Bound the total change of the derivative.
    v=shift(c,lo)
    err=sum(j*abs(v[j])*(hi-lo)**(j-1) for j in range(2,len(v)))
    need(abs(v[1])>err and v[0]*shift(c,hi)[0]<0,'root isolation')


def result():
    core=verify()[0]
    lo,hi=map(F,core['center_triangle_side_interval'])
    left,right=F('1.62476357'),F('1.62476358')
    need(left<lo-3<hi-3<right,'side interval')
    c=equation()
    check_interval(c,left,right)
    return dict(variable='g = L - 3',ascending=c,isolating_interval=[str(left),str(right)])


if __name__=='__main__':
    import json
    print(json.dumps(result(),indent=2))
