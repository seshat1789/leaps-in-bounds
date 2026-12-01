"""Refine incidence colors for the weighted zero-mask cells; exact dictionary keys."""
import argparse,collections,struct,sys,json,time
from pathlib import Path
from fractions import Fraction
from itertools import combinations
from calibrate import TRIPLES,encode,decode,read_blocks
PAIRS=[(a,b,9) for b in range(1,9) for a in range(b)]
def bounds(folder,inputs,templates_path,rounds=2,additional=None):
    weights=collections.Counter()
    for foldername in inputs:
        for path in ([foldername] if foldername.is_file() else sorted(foldername.glob('*.masks'))):
            assert path.stat().st_size%16==0
            for key,w in struct.iter_unpack('<Qq',path.read_bytes()):
                weights[key]+=w
    if additional:weights.update(additional)
    totals=sum(weights.values())
    tables=templates_path.read_text().splitlines()
    parents=[[t for sign,t in zip(pattern,TRIPLES) if sign=='0'] for pattern in tables]
    ids=[{} for _ in range(rounds)]
    groups={}
    oldtemplate=None
    for key,w in weights.items():
        template=key>>36;z=key&((1<<36)-1)
        if oldtemplate!=template:
            oldtemplate=template;old=parents[template]
        triples=old.copy()
        while z:
            bit=z&-z;triples.append(PAIRS[bit.bit_length()-1]);z-=bit
        inc=[[] for _ in range(10)]
        for a,b,c in triples:
            inc[a].append((b,c));inc[b].append((a,c));inc[c].append((a,b))
        degrees=tuple(map(len,inc))
        color=degrees
        for pool in ids:
            new=[]
            for i,edges in enumerate(inc):
                adj=[]
                for b,c in edges:
                    x,y=color[b],color[c];adj.append((x,y) if x<=y else (y,x))
                k=(color[i],tuple(sorted(adj)))
                new.append(pool.setdefault(k,len(pool)))
            color=new
        h=tuple(sorted(color))
        if h not in groups:
            c_to_degree={c:d for c,d in zip(color,degrees)}
            groups[h]=[encode(degrees),c_to_degree,collections.Counter()]
        groups[h][2][color[9]]+=w
    approx=collections.Counter(); coarse_w=collections.Counter(); projective=collections.Counter()
    for H,(coarse,degree,W) in groups.items():
        m=collections.Counter(H)
        mass=max(Fraction(x,144*m[c]) for c,x in W.items())
        projective[coarse]+=-(-mass.numerator//mass.denominator)
        for c,n in m.items():
            approx[coarse,degree[c]]+=-(-mass.numerator*n//mass.denominator)
        for c,x in W.items():coarse_w[coarse,degree[c]]+=x
    coarsebound=collections.Counter()
    for h,c in coarse_w:
        if h in coarsebound:continue
        m=collections.Counter(decode(h))
        mass=max(Fraction(coarse_w[h,c],144*n) for c,n in m.items())
        coarsebound[h]=sum(-(-mass.numerator*n//mass.denominator) for n in m.values())
    result=dict(mask_keys=len(weights),fine_H=len(groups),unique_colors=list(map(len,ids)),weighted_144=totals,raw_fine_nonuniform=sum(v for (h,c),v in approx.items() if h!=0),coarse_nonuniform=sum(v for h,v in coarsebound.items() if h!=0))
    return result,approx,coarse_w,projective
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('templates',type=Path);p.add_argument('folders',type=Path,nargs='+');p.add_argument('--output',type=Path)
    p.add_argument('--rounds',type=int,default=2)
    a=p.parse_args()
    start=time.monotonic();result,counts,weights,projective=bounds(None,a.folders,a.templates,a.rounds)
    result['seconds']=time.monotonic()-start
    if a.output:
        a.output.write_text(''.join(f'{h:x} {c} {x} {weights[h,c]}\n' for (h,c),x in sorted(counts.items())))
    print(json.dumps(result,indent=2))
