import argparse,json,struct
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
TRIPLES=[(a,b,c) for c in range(2,9) for b in range(1,c) for a in range(b)]
def encode(deg):
    h=0
    for d in sorted(deg):h=(h<<6)|d
    return h
def decode(h):return [(h>>(6*j))&63 for j in range(10)]
def read_blocks(folder,step=1):
    weighted=Counter();ordinary=Counter();seen=set();raw=rows=0
    for p in sorted(folder.glob('*.txt')):
        first,last,s,part=map(int,p.stem.split('-'))
        if s!=step:continue
        indexes={i for i in range(max(first,2048*part),min(last,2048*part+2048)) if i%s==0 and i not in (456115,460778)}
        assert not seen.intersection(indexes)
        seen.update(indexes)
        with p.open() as inp:
            tag,n,total=next(inp).split()
            assert tag=='#' and int(n)==len(indexes)
            rows+=int(n);raw+=int(total)
            for row in inp:
                h,c,w,o=row.split();key=int(h,16),int(c)
                weighted[key]+=int(w);ordinary[key]+=int(o)
    return weighted,ordinary,seen,raw
def sum_bounds(weighted,ordinary):
    keys=defaultdict(set)
    for h,c in weighted:keys[h].add(c)
    by_z=Counter();isolated=noiso=ordinary_nongp=0
    for h,colors in keys.items():
        if h==0:continue
        mult=Counter(decode(h))
        mass=max(Fraction(weighted[h,c],144*mult[c]) for c in colors)
        b=sum(max(ordinary[h,c],-(-mass.numerator*m//mass.denominator)) for c,m in mult.items())
        if 0 in mult:isolated+=b
        else:noiso+=b
        by_z[sum(d*m for d,m in mult.items())//3]+=b
        ordinary_nongp+=sum(ordinary[h,c] for c in colors)
    return dict(by_zeros=dict(sorted(by_z.items())),explicit_isolated=isolated,explicit_no_isolate=noiso,ordinary_nongp=ordinary_nongp)
def run(args):
    weighted,ordinary,done,raw=read_blocks(args.blocks)
    # Ordinary known marked classes from processed parents in the disjoint no-isolate stratum.
    partial_known=sum(o for (h,c),o in ordinary.items() if 0 not in decode(h))
    u16=lambda file:struct.unpack('<460779H',file.read_bytes())
    groups=u16(args.orders);sizes=u16(args.cache/'generic.u16');vertices=u16(args.cache/'vertices.u16')
    four=0
    with args.parents.open() as parents,args.hist.open() as hist:
        available=True
        for i,word in enumerate(parents):
            bins=None
            if i!=456115 and available:
                line=hist.readline()
                if line.endswith('\n') and len(line.split())==46:
                    j,*bins=map(int,line.split());assert i==j;four+=1
                else:available=False
            if i in done or i==460778:continue
            if '0' not in word:continue
            g=groups[i];s=sizes[i];v=vertices[i];face=(s-8)//2-v
            assert s%2==0 and face>0
            nonface=s-face
            if bins is not None:
                face=max(face,sum(bins[:15]));nonface=max(nonface,sum(bins[15:]))
            deg=[0]*10
            for sign,t in zip(word,TRIPLES):
                if sign=='0':
                    for x in t:deg[x]+=1
            if deg.count(0)==1:partial_known+=(nonface+g-1)//g
            h=encode(deg);weighted[h,0]+=face*(144//g);ordinary[h,0]+=(face+g-1)//g
    out=sum_bounds(weighted,ordinary)
    # All-parallel plus the ten-point near-pencil with either a rank-two
    # or rank-three deletion. No counted parent can yield that projective type.
    out.update(checked_parents=len(done),raw_exact_cells=raw,four_hist_rows=four,no_isolate_ordinary_floor=partial_known)
    out['lower']=3111341+3+out['explicit_isolated']+max(out['explicit_no_isolate'],partial_known)
    return out
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ('blocks','parents','orders','cache','hist'):parser.add_argument(arg,type=Path)
    print(json.dumps(run(parser.parse_args()),indent=2))
