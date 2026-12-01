"""Combine refined mass bounds, original degree counts and exactly disjoint baselines."""
import argparse,collections,struct,json,time
from pathlib import Path
from fractions import Fraction
from calibrate import read_blocks,decode,encode,TRIPLES
from colored import bounds
def combine(base,folders,hist,parents,groups,cache,mass_callback=None,canonical=None,long_buckets=None):
    begin=time.monotonic()
    weighted,ordinary,done,raw=read_blocks(folders[0])
    maskdone=set(); maskpaths=[]
    for folder in folders:
        for path in folder.glob('*.masks'):
            maskpaths.append(path)
            first,last,step,part=map(int,path.name.split('.')[0].split('-'))
            assert step==1
            ii={i for i in range(max(first,2048*part),min(last,(part+1)*2048)) if i not in (456115,460778)}
            assert not ii.intersection(maskdone)
            maskdone.update(ii)
    u16=lambda file:struct.unpack('<460779H',file.read_bytes())
    g=u16(groups);sizes=u16(cache/'generic.u16');v=u16(cache/'vertices.u16');idx=u16(base/'template-ids.u16')
    missing=collections.Counter()
    known_dense=sum(o for (h,c),o in ordinary.items() if 0 not in decode(h))
    nref=0
    with parents.open() as cat,hist.open() as ref:
        for i,line in enumerate(cat):
            if i==460778:
                assert int(next(ref).split()[0])==i
                continue
            bins=None
            if i!=456115:
                j,*bins=map(int,next(ref).split());assert j==i and len(bins)==45
                nref+=1
            s=sizes[i];face=(s-8)//2-v[i];nonface=s-face
            oldface=0
            if bins is not None:
                oldface=sum(bins[:15]);face=max(face,oldface);nonface=max(nonface,sum(bins[15:]))
            if i in maskdone:extra=face-oldface
            else:extra=face
            if extra:missing[idx[i]<<36]+=extra*(144//g[i])
            if i in done and face==oldface:continue
            if '0' not in line:continue
            d=[0]*10
            for sign,t in zip(line,TRIPLES):
                if sign=='0':
                    for x in t:d[x]+=1
            H=encode(d)
            if i in done:
                # The color zero contributions are exactly these faces.
                weighted[H,0]+=(face-oldface)*(144//g[i])
                ordinary[H,0]+=(face+g[i]-1)//g[i]-(oldface+g[i]-1)//g[i]
            else:
                if d.count(0)==1:known_dense+=(nonface+g[i]-1)//g[i]
                weighted[H,0]+=face*(144//g[i]);ordinary[H,0]+=(face+g[i]-1)//g[i]
    from irrational import counts as perles_counts
    pshape=TRIPLES
    template=idx[456115]
    pattern=(base/'templates.txt').read_text().splitlines()[template]
    old=[0]*10
    for bit,t in zip(pattern,pshape):
        if bit=='0':
            for j in t:old[j]+=1
    samplebins=collections.Counter()
    for z,amount in perles_counts().items():
        if z==0:continue
        missing[(template<<36)|z]+=amount*72
        dd=old.copy()
        for k,(a,b) in enumerate((a,b) for b in range(1,9) for a in range(b)):
            if (z>>k)&1:dd[a]+=1;dd[b]+=1;dd[9]+=1
        samplebins[encode(dd),dd[9]]+=amount
    for (h,c),amount in samplebins.items():
        weighted[h,c]+=amount*72
        ordinary[h,c]+=(amount+1)//2
    if mass_callback is not None:mass_callback(tuple(maskpaths),missing,frozenset(maskdone))
    fine,refined,maskweight,unmarked=bounds(None,maskpaths,base/'templates.txt',additional=missing)
    short=collections.Counter();long=collections.Counter()
    if long_buckets:
        for line in Path(long_buckets).read_text().splitlines():
            h,c,x=line.split();long[int(h,16),int(c)]=int(x)
        assert sum(long.values())==3280299
    structural=collections.Counter()
    if canonical is not None:
        for line in Path(canonical).read_text().splitlines():
            h,c,x=line.split();structural[int(h,16),int(c)]=int(x)
        short_file=Path(str(canonical)+".short")
        if short_file.exists():
            for line in short_file.read_text().splitlines():
                h,c,x=line.split();short[int(h,16),int(c)]=int(x)
        unmarked_file=Path(str(canonical)+".unmarked")
        if unmarked_file.exists():
            for line in unmarked_file.read_text().splitlines():
                h,x=line.split();hh=int(h,16);unmarked[hh]=max(unmarked[hh],int(x))
    bins=collections.defaultdict(dict)
    for h,c in set(weighted)|set(structural)|set(long):bins[h][c]=weighted[h,c]
    iso=dense=0
    byzero=collections.Counter();best_coarse=0;projective=0;deficit_gain=0;with_long=0
    for h,byc in bins.items():
        if h==0:continue
        mult=collections.Counter(decode(h))
        mass=max(Fraction(x,144*mult[c]) for c,x in byc.items())
        coarse={c:max(ordinary[h,c],-(-mass.numerator*m//mass.denominator)) for c,m in mult.items()}
        best_coarse+=sum(coarse.values())
        val=sum(max(coarse[c],refined[h,c],structural[h,c]) for c in mult)
        with_long+=sum(max(coarse[c],refined[h,c],structural[h,c],short[h,c]+long[h,c]) for c in mult)
        U=max(unmarked[h],max(-(-ordinary[h,c]//m) for c,m in mult.items()))
        projective+=U;deficit_gain+=max(0,10*U-val)
        if 0 in mult:iso+=val
        else:dense+=val
        byzero[sum(m*c for c,m in mult.items())//3]+=val
    return dict(degree_parents=len(done),fine_parents=len(maskdone),ordinary_cells=raw,hist_rows=nref+1,fine=fine,nonuniform_isolated=iso,nonuniform_no_isolate=dense,no_isolate_ordinary_floor=known_dense,known_gp=3111341,near_and_parallel=3,lower=3111341+3+iso+max(dense,known_dense),with_disjoint_long_buckets=3111341+1+with_long,coarse_nongp=best_coarse,projective_nongp=projective,gross_deficit_gain=deficit_gain,global_deficit_upper=197508,with_deficit=3111341+3+max(iso+max(dense,known_dense),iso+dense+max(0,deficit_gain-197508)),by_zeros=dict(sorted(byzero.items())),seconds=time.monotonic()-begin)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('hist','parents','orders','cache','folders'):p.add_argument(arg,type=Path,nargs='+' if arg=='folders' else None)
    p.add_argument("--canonical",type=Path)
    p.add_argument("--long-buckets",type=Path)
    a=p.parse_args()
    print(json.dumps(combine(Path(__file__).parent,a.folders,a.hist,a.parents,a.orders,a.cache,canonical=a.canonical,long_buckets=a.long_buckets),indent=2))
