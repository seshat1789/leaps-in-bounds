"""Audit the order-type bounds from signed words, independent chamber controls and rational mass."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import lcm
from pathlib import Path
import argparse, gzip, json, re

here=Path(__file__).resolve().parent
r=here.parent
lex=list(combinations(range(10),3))
colex=sorted(lex,key=lambda t:t[::-1])
pairs=list(combinations(range(10),2))
pairid={p:i for i,p in enumerate(pairs)}
@lru_cache(maxsize=30000)
def incidence(z):
    flats=[(1<<a)|(1<<b) for a,b in pairs]
    for i in z:
        a,b,c=colex[i]
        for x,y,k in ((a,b,c),(a,c,b),(b,c,a)):flats[pairid[x,y]]|=1<<k
    lines=set(flats)
    profile=tuple(sorted(t.bit_count() for t in lines if t.bit_count()>2))
    signature=tuple(sorted(tuple(sorted(t.bit_count() for t in lines if t>>i&1)) for i in range(10)))
    return profile,1+sum(t.bit_count()-1 for t in lines),signature
def zeroes(s):
    return tuple(m.start() for m in re.finditer('0',s))
def check(a):
    earlier=json.loads(a.exclusions.read_text())
    forbidden=set(earlier['symmetric_keys']);assert len(forbidden)==914
    massrows=[line.split() for line in a.masses.read_text().splitlines()]
    sym=[json.loads(line) for line in a.symmetric.open()]
    control={w:(int(g),int(f),int(o)) for w,g,f,o in (s.split() for s in a.controls.open())}
    assert len(control)==len(sym)==len({s['key'] for s in sym})==53999
    scale=lcm(*(int(row[2]) for row in massrows),*(s['g'] for s in sym))
    tab=Counter();weight=Counter();bonus=Counter();F={};bad=Counter();symmetric_words=Counter()
    for k,num,den in massrows:
        mask=int(k,16);z=tuple(sorted(colex.index(t) for i,t in enumerate(lex) if mask>>i&1))
        pr,f,_=incidence(z);F[pr]=f;tab[pr]+=int(num)*(scale//int(den))
    for row in sym:
        w=row['word'];pr,f,invariant=incidence(zeroes(w));g,fc,o=control[w]
        assert (g,fc,o)==(row['g'],row['F'],row['orbits']) and f==fc and g>1
        if row['key'] in forbidden:
            bad[bool(pr)]+=f-o
            symmetric_words[bool(pr),invariant]+=1
        elif w.count('0')<=4 or len(pr)<=2 or max(pr)>=5:
            unit=scale//g;weight[pr]+=unit;bonus[pr]+=scale*o-f*unit;F[pr]=f
    all_faces=Counter();marks=0;number=0;actual=Counter()
    for line in a.nonreal_words.open():
        word,m=line.split();m=int(m);z=zeroes(word);assert z
        profile,f,invariant=incidence(z);number+=1;marks+=m;all_faces[True]+=f
        if m<10:actual[True,invariant]+=1
    assert actual==Counter({k:v for k,v in symmetric_words.items() if k[0]})
    with gzip.open(a.seeds,'rt') as src:
        words=[json.loads(l)['word'] for l in src]
    assert len(set(words))==len(words)==242 and all(len(w)==120 and '0' not in w for w in words)
    all_faces[False]=sum(incidence(zeroes(w))[1] for w in words)
    costs=[all_faces[k]-bad[k] for k in (False,True)]
    upper=json.loads(a.abstract.read_text())['order_types']-sum(costs)
    bucket={p:-(-(max(tab[p],weight[p])*f+bonus[p])//scale) for p,f in F.items()}
    lower=1+sum(bucket.values())
    assert number==420713 and marks==4203429 and costs==[10635,16942196] and upper==earlier['upper'] and bucket[()]==14309547
    return dict(upper=upper,lower=lower,uniformReal=bucket[()],excludedOrderTypes=costs,
                nonuniformExcludedClasses=number,nonuniformExcludedMarkings=marks,
                symmetricExclusions=sum(symmetric_words.values()),nonuniformSymmetricInvariants=sum(actual.values()),
                independentlyCheckedChamberControls=len(control),profiles=len(bucket),integerScale=scale,nearPencil=1)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('exclusions','masses','symmetric','controls','nonreal-words','seeds','abstract','out'):
        parser.add_argument('--'+name,required=True,type=Path)
    args=parser.parse_args()
    result=check(args)
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(result)
