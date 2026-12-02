"""Express all ten independent frame parameters in three explicit real cubic fields."""
import json,itertools,math,sys
from fractions import Fraction
from pathlib import Path
import sympy as sp
from sympy.polys.numberfields import round_two
x=sp.Symbol('x')
bases={-23:[-1,-1,0,1],-44:[-1,-1,-1,1],49:[-1,-2,1,1]}
def mul(a,b,base):
    c=[0]*5
    for i,y in enumerate(a):
        for j,z in enumerate(b):c[i+j]+=y*z
    for i in (4,3):
        for j in range(3):c[i-3+j]-=c[i]*base[j]
    return c[:3]
def run(inp,out):
    result=[]
    for r in json.loads(inp.read_text()):
        p=r['polynomial']
        f=sp.Poly(sum(c*x**i for i,c in enumerate(p)),x)
        _,disc=round_two(f)
        base=bases[int(disc)]
        assert round_two(sp.Poly(sum(c*x**i for i,c in enumerate(base)),x))[1]==disc
        sols=[]
        for d in range(1,9):
            for a in itertools.product(range(-5,6),repeat=3):
                if math.gcd(d,*a)!=1:continue
                square=mul(a,a,base);cube=mul(square,a,base)
                if all(p[0]*d**3*int(j==0)+p[1]*d*d*a[j]+p[2]*d*square[j]+p[3]*cube[j]==0 for j in range(3)):
                    sols.append([*a,d])
            if sols:break
        assert sols
        result.append(dict(key=r['key'],discriminant=int(disc),modulus=base,parameter=sols[0]))
    out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
