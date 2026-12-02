"""Sharper history moments for equal suffixes and distinct common-secant suffixes."""
import argparse,hashlib,itertools,json,math
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
w=Path(__file__).resolve().parent
T=sorted(itertools.combinations(range(9),3),key=lambda q:q[::-1])
pairs=list(itertools.combinations(range(9),2))
@lru_cache(maxsize=16384)
def stats(pattern):
    lines={p:set(p) for p in pairs}
    for t,b in zip(T,pattern):
        if b==48:
            for p in itertools.combinations(t,2):lines[p].update(t)
    L=set(map(frozenset,lines.values()))
    disjoint=sum(a.isdisjoint(b) for a,b in itertools.combinations(L,2))
    # Each non-old vertex of these secants carries disjoint supports, hence at most four lines.
    vertices=(disjoint+5)//6
    # Every fixed realization has these distinct open intervals on each old secant.
    # Projection from i outside a line maps its intervals into at most degree(i) sectors.
    degree=[sum(i in line for line in L) for i in range(9)]
    H=B=0
    for line in L:
        dis=[other for other in L if not line&other]
        cap=(9-len(line))//2
        distinct=(len(dis)+cap-1)//cap if dis else 0
        distinct=max([distinct]+[sum(i in other for other in dis) for i in range(9) if i not in line])
        intervals=len(line)+distinct
        H+=intervals*(intervals-1)
        for i in range(9):
            if i in line:continue
            q,r=divmod(intervals,degree[i])
            B+=degree[i]*q*(q-1)+2*q*r
    return len(L),vertices,H,B
def floor_root(x,d):
    if d==1:return x
    if d==2:return math.isqrt(x)
    y=1<<((x.bit_length()+2)//3)
    while True:
        t=(2*y+x//(y*y))//3
        if t>=y:return y
        y=t
def moments(e,f,s,L,V,intervalPairs,agreement,d,strong):
    pairs=e*(e-1);left=210*s
    a7=min(210*min(18*e,pairs),left//7);left-=7*a7
    a6=min(210*min(102*e,pairs)-a7,left//6);left-=6*a6
    a5=left//5
    assert left%5==0 and a7+a6+a5<=210*pairs
    q,r=divmod(e-f,L)
    H=L*q*(q-1)+2*q*r
    if strong==2:H=max(H,intervalPairs)
    power=1
    for k in range(d):
        lo=1+2*k
        diag=f*(4*(9+k))**d+(e-f-(V if strong else 0))*2**d
        assert diag>=0 and 0<=V<=e-f
        v=210*(diag+pairs*lo**d-(H*(lo**d-1) if strong else 0))
        if strong==2:v-=210*agreement*((lo+2)**d-lo**d)
        v+=sum(a*((lo+2*t)**d-lo**d) for t,a in [(5,a5),(6,a6),(7,a7)])
        power*=v**(d-k)
    return floor_root(power//(210**(d*(d+1)//2)),d)
def check_inputs(cache,occupancy):
    for src,digest in ((cache/'positive-actions.txt','bef6911dede89d95dcf8b811f7cbd41c40dbd0918a64c53858c761e942a279d5'),(cache/'positive-parents.txt','57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd'),(occupancy,'2d4ac76ae60a128cb2ec1b529ad876e302265739dedcc6426a3d2797d1b3d371')):
        assert hashlib.sha256(src.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest,src

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path);parser.add_argument('occupancy',type=Path);parser.add_argument('destination',type=Path)
    a=parser.parse_args();groups={};fixcharge={}
    check_inputs(a.cache,a.occupancy)
    for l in (a.cache/'positive-actions.txt').open():
        i,g,actions=l.split();g=int(g);idx=int(i);groups[idx]=g
        value=Q()
        for code in actions.split(','):
            p=[(ord(c)-65)%9 for c in code];f=sum(i==j for i,j in enumerate(p))
            if f<9 and all(p[p[i]]==i for i in range(9)):value+=Q(36*f,(11-f)*g)
        fixcharge[idx]=value
    sums={str(m):{str(n):[0,0] for n in [10,11,12]} for m in ['same','secants','intervals']}
    E=0;charge=Q()
    with a.occupancy.open() as inp,(a.cache/'positive-parents.txt').open('rb') as words:
        for i,(l,word) in enumerate(zip(inp,words,strict=True)):
            j,e,f,s=map(int,l.split());assert i==j
            L,V,H,B=stats(word.strip().translate(bytes.maketrans(b'+-',b'11')))
            g=groups.get(i,1);E+=e;charge+=e*fixcharge.get(i,0)
            for n in (10,11,12):
                for m in sums:
                    h=moments(e,f,s,L,V,H,B,n-9,{'same':0,'secants':1,'intervals':2}[m])
                    acc=sums[m][str(n)];acc[0]+=h;acc[1]+=h*(144//g)
    result={}
    for m,dd in sums.items():
        tab={}
        for n in [10,11,12]:
            k=n-1;raw,weighted=dd[str(n)];ec=E if n==10 else dd[str(n-1)][0]
            I=Q(weighted,144*math.perm(n,n-9));G=Q(k*(k-1)*ec,4)
            J=charge if n==10 else (Q(80) if n==11 else Q(154,3))*ec
            R=1
            for nf in range(1,n-6):
                d=math.comb(nf,2);mline=n+1-nf
                R+=(n+1)*math.factorial(d)*2**max(d-1,0)*math.comb(mline+2*d,mline)
            tab[n]=dict(raw=raw,weighted=weighted,identity=str(I),longCycle=str(G),involution=str(J),rich=R,upper=int(I+G+J+R))
        result[m]=tab
    a.destination.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
