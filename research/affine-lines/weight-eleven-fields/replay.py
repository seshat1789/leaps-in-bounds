"""Independently evaluate all integer and algebraic witnesses and certify field counts."""
from pathlib import Path
from itertools import combinations,permutations
from tempfile import TemporaryDirectory
import argparse,gzip,json,subprocess
import sympy as sp
from arithmetic import all_shapes
HERE=Path(__file__).parent.resolve()
LEX=list(combinations(range(10),3))
TRIPLES=sorted(LEX,key=lambda t:t[::-1])
PERMS=[(i,j,k,(-1)**((i>j)+(i>k)+(j>k))) for i,j,k in permutations(range(3))]
def determinant(u,v,w):
    return sum(s*u[i]*v[j]*w[k] for i,j,k,s in PERMS)
def signs(values):
    return ''.join('+' if s>0 else '-' if s<0 else '0' for s in values)
def rational(row):
    p=row['points']
    assert len(p)==10 and all(len(q)==3 and all(type(x) is int for x in q) for q in p)
    return signs(determinant(p[i],p[j],p[k]) for i,j,k in TRIPLES)
def algebraic(row,proven):
    assert row['shape'] in proven
    t=sp.Symbol('t')
    def poly(a):return sp.Poly.from_list(list(reversed(a)),t,domain=sp.QQ)
    f=poly(row['minimum'])
    assert f.degree()>1 and f.is_irreducible
    lo,hi=map(sp.Rational,row['interval'])
    assert lo<hi and f.count_roots(lo,hi)==1
    pts=[[poly(q) for q in col] for col in row['points']]
    assert len(pts)==10 and all(len(col)==3 for col in pts)
    out=[]
    for a,b,c in TRIPLES:
        p=determinant(pts[a],pts[b],pts[c]).rem(f)
        if p.is_zero:out.append(0);continue
        while p.count_roots(lo,hi) or not p.eval(lo) or not p.eval(hi):
            lo,hi=f.refine_root(lo,hi,steps=4)
        value=p.eval((lo+hi)/2)
        out.append(1 if value>0 else -1)
    word=signs(out)
    assert sum(1<<j for j,tr in enumerate(LEX) if word[TRIPLES.index(tr)]=='0')==int(row['shape'],16)
    return word
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--abstract',type=Path,required=True,help='Directory containing classes.jsonl and joins.json')
    parser.add_argument('--perles',type=Path,required=True,help='Perles geometry reference.json')
    parser.add_argument('--pencil',type=Path,required=True,help='Signed pencil canonicalizer exporting algebra(10)')
    parser.add_argument('--output',type=Path,help='Optional independently classified key table')
    a=parser.parse_args();proven=all_shapes()
    with TemporaryDirectory() as tmp:
        rows=Path(tmp)/'words.jsonl'
        with rows.open('w',encoding='utf-8',newline='\n') as out:
            for field,check in [('rational',rational),('algebraic',lambda x:algebraic(x,proven))]:
                with gzip.open(HERE/(field+'.jsonl.gz'),'rt',encoding='ascii') as f:
                    for row in map(json.loads,f):
                        print(json.dumps({'key':row['key'],'word':check(row),'field':field}),file=out)
        cmd=['node',HERE/'join.cjs',rows,a.abstract.resolve(),a.perles.resolve(),a.pencil.resolve()]
        if a.output:cmd.append(a.output.resolve())
        subprocess.run(cmd,check=True)
if __name__=='__main__':main()
