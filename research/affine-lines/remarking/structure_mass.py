"""Compute exact incidence hypergraph classes and their vertex orbit weights."""
import collections,json,struct,time,sys
from fractions import Fraction
from pathlib import Path
import structure
from calibrate import encode
def measure(inputs,extra,base,cache=None):
    weights=collections.Counter(extra)
    for path in inputs:
        for key,w in struct.iter_unpack('<Qq',path.read_bytes()):weights[key]+=w
    templates=[[t for sign,t in zip(s,structure.OLD) if sign=='0'] for s in (base/'templates.txt').read_text().splitlines()]
    fast={}
    types={};group=collections.Counter()
    if cache is not None:
        cache.mkdir(exist_ok=True)
        for seg in sorted(cache.glob('*.jsonl')):
            with seg.open() as f:
                for line in f:
                    key,h,c,parts=json.loads(line)
                    fast[key]=(h,c)
                    if parts:types[h]=parts
    writer=None;size=0;part=0
    if cache is not None:part=len(list(cache.glob('*.jsonl')))
    def flush():
        nonlocal writer,part,size
        if writer is not None:
            writer.close();(cache/'partial.tmp').replace(cache/f'{part:05d}.jsonl');part+=1;size=0;writer=None
    for key,w in weights.items():
        if key in fast:
            h,c=fast[key]
        else:
            e=templates[key>>36].copy();z=key&((1<<36)-1)
            while z:
                bit=z&-z;e.append(structure.PAIRS[bit.bit_length()-1]);z-=bit
            h,masks=structure.canon(e);c=masks[9]
            parts=None
            if h not in types:
                d=[0]*10
                for a,b,v in e:d[a]+=1;d[b]+=1;d[v]+=1
                parts=sorted(set(zip(masks,d)));types[h]=parts
            if cache is not None:
                if writer is None:writer=(cache/'partial.tmp').open('w')
                writer.write(json.dumps([key,h,c,parts],separators=(',',':'))+'\n');size+=1
                if size>=8192:flush()
        group[h,c]+=w
    flush()
    observations=collections.defaultdict(dict)
    for (h,c),w in group.items():observations[h][c]=w
    approx=collections.Counter();projective=collections.Counter();flat_marked=collections.Counter();short=collections.Counter();masssum=Fraction()
    for h,by_mark in observations.items():
        mass=max(Fraction(w,144*c.bit_count()) for c,w in by_mark.items())
        masssum+=mass
        pairs=collections.Counter()
        for ix,t in enumerate(structure.TRIPS):
            if (h>>ix)&1:
                for a,b in ((t[0],t[1]),(t[0],t[2]),(t[1],t[2])):pairs[a,b]+=1
        L=2+max(pairs.values(),default=0)
        degree_counts=[]
        for color,d in types[h]:
            degree_counts += [d]*color.bit_count()
        assert len(degree_counts)==10
        b=encode(degree_counts)
        projective[b]+=-(-mass.numerator//mass.denominator)
        for color,d in types[h]:
            q=-(-mass.numerator*color.bit_count()//mass.denominator)
            approx[b,d]+=q;flat_marked[L]+=q
            if L in (3,4):short[b,d]+=q
    return dict(by_largest_flat=dict(sorted(flat_marked.items())),mask_keys=len(weights),incidence_types=len(observations),weight_total=sum(weights.values()),lower_nongp=sum(v for (h,c),v in approx.items() if h!=0)),approx,projective,short
