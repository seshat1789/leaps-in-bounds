"""Independently multiply the integer pairs a+b?5 for every realized Perles suffix."""
import itertools,json,argparse
from pathlib import Path
TRIPS=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1])
def mul(x,y):
    a,b=x;c,d=y
    return a*c+5*b*d,a*d+b*c
def add(x,y,sign=1):return (x[0]+sign*y[0],x[1]+sign*y[1])
def signed(d):
    a,b=d
    if a*b>=0:return (a+b>0)-(a+b<0)
    return ((a>0)-(a<0))*((a*a>5*b*b)-(a*a<5*b*b))
def word(points):
    out=[]
    for i,j,k in TRIPS:
        q=(0,0)
        for t in range(3):
            u,v=(t+1)%3,(t+2)%3
            q=add(q,mul(points[i][t],add(mul(points[j][u],points[k][v]),mul(points[j][v],points[k][u]),-1)))
        out.append('-0+'[1+signed(q)])
    return ''.join(out)
def parent(r):
    t=(1,r['branch']);zero=(0,0);one=(1,0);two=(2,0)
    cols=[(one,zero,zero),(zero,one,zero),(two,t,zero),(t,two,zero),(zero,zero,one),
          (one,zero,one),(zero,one,one),(two,t,two),(t,two,two)]
    return [[(-a,-b) if r['mask']>>i&1 else (a,b) for a,b in cols[j]] for i,j in enumerate(r['order'])]
def run(geo,abstract,out):
    expected=set(json.loads((geo/'reference.json').read_text())['real_keys'])
    flip=str.maketrans("+-","-+")
    ext={min(x,x.translate(flip)):k for x,k in (r.split() for r in (abstract/'extensions.tsv').read_text().splitlines())}
    hits={};seen=set();parents=set()
    for r in map(json.loads,(geo/'witnesses.jsonl').read_text().splitlines()):
        P=parent(r)+[r['point']];wr=word(P)
        assert wr[84:]==r['suffix'] and r['suffix'] not in seen
        parents.add(wr[:84]);seen.add(r['suffix'])
        k=ext[r['suffix']]
        hits.setdefault(k,dict(key=k,word=wr,points=P))
    assert len(seen)==206 and len(parents)==1 and set(hits)==expected and len(hits)==111
    out.write_bytes(''.join(json.dumps(hits[k],separators=(',',':'))+'\n' for k in sorted(hits)).encode())
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('geometry','abstract','output'):a.add_argument(k,type=Path)
    opt=a.parse_args();run(opt.geometry,opt.abstract,opt.output)

