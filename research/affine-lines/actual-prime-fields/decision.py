"""Decide realizability over F_p. The caller supplies a prime p."""
import argparse,json
from pathlib import Path
HERE=Path(__file__).parent.resolve()
def rem(a,b,p):
    a=[int(x)%p for x in a]
    while a and not a[-1]:a.pop()
    iv=pow(b[-1],-1,p)
    while len(a)>=len(b):
        n=a[-1]*iv%p;offset=len(a)-len(b)
        for j,c in enumerate(b):a[offset+j]=(a[offset+j]-n*c)%p
        while a and not a[-1]:a.pop()
    return a
def product(a,b,f,p):
    c=[0]*(len(a)+len(b))
    for j,u in enumerate(a):
        for k,v in enumerate(b):c[j+k]=(c[j+k]+u*v)%p
    return rem(c,f,p)
def has_root(f,p):
    f=[c%p for c in f]
    while f and not f[-1]:f.pop()
    if not f:return True
    if len(f)==1:return False
    power=p;v=[1];a=[0,1]
    while power:
        if power&1:v=product(v,a,f,p)
        power//=2
        if power:a=product(a,a,f,p)
    v+= [0]*(2-len(v));v[1]=(v[1]-1)%p
    b=rem(v,f,p)
    while b:f,b=b,rem(f,b,p)
    return len(f)>1
def generic(c,p):
    if p==2:return False
    if isinstance(c,list):return has_root(c,p)
    if c=='Phi10':return p%5==1
    return pow(c%p,(p-1)//2,p)==1
def decision(r,p):
    if str(p) in r['overrides']:return r['overrides'][str(p)]
    return generic(r['criterion'],p)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('shape');ap.add_argument('prime',type=int)
    args=ap.parse_args();rows=json.loads((HERE/'rules.json').read_bytes())
    print('representable' if decision(rows[args.shape],args.prime) else 'nonrepresentable')
