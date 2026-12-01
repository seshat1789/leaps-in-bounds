"""Enumerate all simple real extensions of the signed Perles parent, with exact witnesses."""
from itertools import combinations, permutations
from collections import Counter
import json
from pathlib import Path
from perles_field import SIGNS, determinant_sign as det, normalized_cross as join, multiply

ROOT = Path(__file__).parent
pairs = [(i,j) for j in range(1,9) for i in range(j)]
triples = [(i,j,k) for k in range(2,9) for j in range(k) for i in range(j)]
alphabet = {-1:'-',0:'0',1:'+'}
flip = str.maketrans('+-','-+')
def norm(word):
    return min(word,word.translate(flip))
def scale(p,n):
    return tuple((n*a,n*b) for a,b in p)
def add(p,q):
    return tuple((a+c,b+d) for (a,b),(c,d) in zip(p,q))
def sgn(p,q):
    a,b=map(sum,zip(*(multiply(x,y) for x,y in zip(p,q))))
    if a*b>=0:return (a+b>0)-(a+b<0)
    return ((a>0)-(a<0))*((a*a>5*b*b)-(a*a<5*b*b))
def col(*entries):
    return tuple(v if isinstance(v,tuple) else (v,0) for v in entries)
def labeled_model(branch):
    t=(1,branch);pts=[col(1,0,0),col(0,1,0),col(2,t,0),col(t,2,0),col(0,0,1),col(1,0,1),col(0,1,1),col(2,t,2),col(t,2,2)]
    target=SIGNS.decode()
    zeros={v for v,s in zip(triples,target) if s=='0'}
    for first in permutations(range(4)):
        for last in permutations(range(5,9)):
            order=first+(4,)+last
            if {tuple(sorted(order[i] for i in v)) for v in zeros}!=zeros:continue
            pp=[pts[i] for i in order]
            raw=[det(pp[i],pp[j],pp[k]) for i,j,k in triples]
            for mask in range(512):
                if all(alphabet[s*(-1 if ((mask>>i)^(mask>>j)^(mask>>k))&1 else 1)]==x for (i,j,k),s,x in zip(triples,raw,target)):
                    yield [scale(p,-1 if mask>>i&1 else 1) for i,p in enumerate(pp)],order,mask

def run(pts):
    lines={join(pts[i],pts[j]) for i,j in pairs}
    vertices={join(a,b) for a,b in combinations(lines,2)}
    incident={l:[v for v in vertices if sgn(l,v)==0] for l in lines}
    old={join(*next((a,b) for a,b in combinations(lines,2) if sgn(a,p)==sgn(b,p)==0)) for p in pts}
    from perles_field import raw_cross
    raw=[raw_cross(pts[i],pts[j]) for i,j in pairs]
    def word(v):return ''.join(alphabet[sgn(l,v)] for l in raw)
    records={};edges={}
    def take(v,kind):
        w=word(v);key=norm(w)
        if key in records:assert records[key]['kind']==kind
        else:records[key]=dict(kind=kind,point=v if key==w else scale(v,-1))
        return key
    for v in vertices-old:take(v,'vertex')
    for line,vs in incident.items():
        local={}
        for a,b in combinations(vs,2):
            for pol in (1,-1):
                v=add(a,scale(b,pol))
                if any(sgn(l,v)==0 for l in lines if l!=line):continue
                local[take(v,'edge')]=v
        assert len(local)==len(vs)
        direction=next(p for p in pts if sgn(line,p))
        for v in local.values():
            base=word(v)
            for s in (1,-1):
                k=1
                while True:
                    p=add(scale(v,k),scale(direction,s));w=word(p)
                    if '0' not in w and all(x=='0' or x==y for x,y in zip(base,w)):break
                    k*=2
                take(p,'face')
    counts=Counter(r['kind'] for r in records.values())
    assert counts==dict(vertex=33,edge=107,face=66)
    return records
def main():
    union={};report={}
    for branch in (1,-1):
        report[str(branch)]=[]
        for pts,order,mask in labeled_model(branch):
            rows=run(pts);report[str(branch)].append(dict(order=order,flipMask=mask,counts=dict(Counter(r['kind'] for r in rows.values()))))
            for w,r in rows.items():union.setdefault(w,dict(branch=branch,order=order,mask=mask,**r))
        assert len(report[str(branch)])==2
    (ROOT/'witnesses.jsonl').write_bytes(''.join(json.dumps(dict(suffix=w,**r),separators=(',',':'))+'\n' for w,r in sorted(union.items())).encode())
    report['union']=len(union)
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
