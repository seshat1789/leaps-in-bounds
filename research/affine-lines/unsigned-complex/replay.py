import itertools,json
from collections import Counter
from fractions import Fraction
from pathlib import Path
import chart as C

HERE=Path(__file__).parent.resolve()
def poly(coeffs):return trim([Fraction(*pair) for pair in coeffs])
def trim(f):
    while f and not f[-1]:f.pop()
    return f
def add(f,g,sign=1):
    return trim([a+sign*b for a,b in itertools.zip_longest(f,g,fillvalue=0)])
def mul(f,g):
    r=[0]*(len(f)+len(g))
    for i,c in enumerate(f):
        for j,d in enumerate(g):r[i+j]+=c*d
    return trim(r)
def mod(f,g):
    f=f[:]
    while len(f)>=len(g):
        c=f[-1]/g[-1];delta=len(f)-len(g)
        for i,k in enumerate(g):f[i+delta]-=c*k
        trim(f)
    return f
def coprime(f,g):
    while g:f,g=g,mod(f,g)
    return len(f)==1
def field_witness(r):
    s=r['shape'];mask=int(s,16);f=poly(r['polynomial']);pts=[[poly(a) for a in p] for p in r['points']]
    C.test(len(f)>1 and len(pts)==10 and all(len(p)==3 for p in pts),'Invalid field model')
    for j,(a,b,c) in enumerate(C.TRIPLES):
        A,B,D=pts[a],pts[b],pts[c];det=[]
        for i,h,k in ((0,1,2),(1,2,0),(2,0,1)):
            det=add(det,mul(A[i],add(mul(B[h],D[k]),mul(B[k],D[h]),-1)))
        residue=mod(det,f)
        if mask>>j&1:C.test(not residue,'Prescribed incidence fails')
        else:C.test(coprime(f,residue),'Basis determinant does not remain nonzero at every root')
    return len(f)-1

def noncomplex(r):
    if 'relations' not in r:return C.verify_relation(r)
    rels=r['relations']
    C.test(len(rels)==2==len(r['bezout']) and all(t['shape']==r['shape'] for t in rels),'Invalid obstruction branches')
    C.test(all(t['frame']==rels[0]['frame'] and t['steps']==rels[0]['steps'] for t in rels),'Incompatible charts')
    h=[C.verify_relation(t) for t in rels];a=[C.decode(y) for y in r['bezout']]
    C.test(C.add(C.mul(h[0],a[0]),C.mul(h[1],a[1]))==C.ONE,'Invalid coprimality certificate')
    return 'incompatibleIncidences'
def field_condition(r,witness):
    from math import isqrt
    D=r['field'];relation=r['relation']
    C.test(r['shape']==witness['shape']==relation['shape'],'Field evidence refers to different shapes')
    h=C.verify_relation(relation)
    f=poly(witness['polynomial'])
    if D=='Phi10':
        j=r['variable']
        C.test(isinstance(j,int) and 0<=j<8,'Invalid chart variable')
        goal={}
        for d,c in enumerate((1,-1,1,-1,1)):
            mon=[0]*8;mon[j]=d;goal[tuple(mon)]=c
        C.test(h==goal and f==[1,-1,1,-1,1],'Tenth cyclotomic polynomial mismatch')
    else:
        C.test(D in (-1,-3,-7) and len(f)==3,'Invalid quadratic field')
        c,b,a=f;disc=(b*b-4*a*c)/D
        C.test(disc>0 and isqrt(disc.numerator)**2==disc.numerator and isqrt(disc.denominator)**2==disc.denominator,
               'Quadratic witness is in the wrong field')
        cols,flat=C.verify(relation)
        L=C.decode(r['numerator']);S=C.nonzero_product(*r['denominator'],cols,flat);Q=C.decode(r['multiplier'])
        lhs=C.add(C.mul(L,L),C.mul({C.ORIGIN:D},C.mul(S,S)),-1)
        C.test(lhs==C.mul(h,Q),'Invalid square-class identity')
    return str(D)


def main():
    import argparse
    parser=argparse.ArgumentParser(description='Verify complex realizability certificates for the 201 unorientable patterns.')
    parser.add_argument('--catalogue',type=Path);args=parser.parse_args()
    yes=json.loads((HERE/'complex.json').read_bytes());no=json.loads((HERE/'noncomplex.json').read_bytes())
    shapes={r['shape'] for r in yes+no};C.test(len(shapes)==len(yes)+len(no)==201,'Overlapping or missing certificates')
    if args.catalogue:
        src=json.loads(args.catalogue.read_bytes())
        C.test(shapes=={s for s,v in src.items() if v['status']=='unorientable'},'Input set mismatch')
    negatives=Counter(noncomplex(r) for r in no);positives=Counter(field_witness(r) for r in yes)
    C.test(len(yes)==77 and len(no)==124,'Incorrect complex partition')
    conditions=json.loads((HERE/'field-conditions.json').read_bytes())
    models={r['shape']:r for r in yes}
    C.test(len(conditions)==len(models) and {r['shape'] for r in conditions}==set(models),'Missing ground-field certificate')
    fields=Counter(field_condition(r,models[r['shape']]) for r in conditions)
    print(json.dumps({'minimalFields':fields,'complex':len(yes),'witnessDegrees':positives,'noncomplex':len(no),'contradictions':negatives},sort_keys=True))
if __name__=='__main__':main()
