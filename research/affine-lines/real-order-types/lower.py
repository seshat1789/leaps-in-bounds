"""Lower bound for real affine order types using projective mass and certified chamber corrections."""
import argparse,hashlib,json
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import comb,ceil
from pathlib import Path

lex=list(combinations(range(10),3))
colex=sorted(lex,key=lambda t:t[::-1])
def profile(triples):
    joins={}
    for t in triples:
        mask=sum(1<<i for i in t)
        for pair in combinations(t,2):joins[pair]=joins.get(pair,0)|mask
    sizes=tuple(sorted((m.bit_count() for m in set(joins.values())),reverse=True))
    return sum(comb(k,3) for k in sizes),sizes
def faces(sizes):return 46-sum(comb(k-1,2) for k in sizes)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('table',type=Path);p.add_argument('out',type=Path)
p.add_argument('--symmetric',type=Path,required=True,help='Complete connected symmetry catalogue, merged.jsonl')
p.add_argument('--exclusions',type=Path,required=True,help='Certified key join, binary-result.json')
p.add_argument('--text-exclusions',type=Path,help='Independent signed-word exclusion join, text-result.json')
p.add_argument('--nonreal-words',type=Path,required=True,help='420,713 distinct nonuniform exclusions, each with its marking count')
p.add_argument('--four',action='store_true',help='Use only after all four-zero real classes are verified.')
args=p.parse_args()
sym=args.symmetric;bad=args.exclusions
badReport=json.loads(bad.read_text())
forbidden=set(badReport['symmetric_keys']);assert len(forbidden)==914
assert badReport['uniform']['classes']==242 and badReport['uniform']['symmetric']==17
assert badReport['nonuniform']['classes']==420713 and badReport['nonuniform']['symmetric']==897
if args.text_exclusions:assert forbidden==set(json.loads(args.text_exclusions.read_text())['symmetric_keys'])
mass=Counter();seen=set()
for line in args.table.read_text().splitlines():
    key,a,b=line.split();key=int(key,16);assert 0<=key<1<<120 and key not in seen;seen.add(key)
    zeros=[t for j,t in enumerate(lex) if key>>j&1]
    prof=profile(zeros);assert prof[0]==len(zeros) and (not prof[1] or prof[1][0]<9)
    mass[prof]+=Q(int(a),int(b))
assert len(seen)==4905
correction=Counter();symmetricMass=Counter();ncert=Counter();nexcluded=Counter();used=set();allKeys=set()
for r in map(json.loads,sym.open()):
    key=r['key'];assert key not in allKeys;allKeys.add(key)
    zeros=[colex[j] for j in range(120) if r['word'][j]=='0']
    prof=profile(zeros);z,sizes=prof
    F=faces(sizes);assert z==len(zeros) and F==r['F'] and max(sizes,default=0)<9
    if key in forbidden:nexcluded[prof]+=1;continue
    if not (z<=(4 if args.four else 3) or len(sizes)<=2 or max(sizes,default=0)>=5):continue
    g=r['g'];c=r['orbits']-Q(F,g);assert c>=0 and g>1
    correction[prof]+=c;symmetricMass[prof]+=Q(1,g);ncert[prof]+=1;used.add(key)
assert len(allKeys)==53999 and forbidden<=allKeys and nexcluded[(0,())]==17
assert mass[(0,())]==Q(13991896,45)
def sectors(prof):
    z,sizes=prof;out=[]
    if len(sizes)<=2:out.append('atMostTwoRich')
    if max(sizes,default=0)>=5:out.append('longFlat')
    if all(k==3 for k in sizes) and z<=4:out.append('linear'+str(z))
    return out
# The denominator is an independently exhaustive *class* census. All exported
# types are distinct proved exclusions. Inclusion plus equal cardinality proves
# equality of sets in each sector. Compare its symmetric subset too.
expected={'atMostTwoRich':15396,'longFlat':207,'linear0':242,'linear1':2452,
          'linear2':11700,'linear3':33425,'linear4':63322}
found=Counter({'linear0':242,'atMostTwoRich':242})
syms=Counter({'linear0':17,'atMostTwoRich':17});nrows=nsyms=0
with args.nonreal_words.open('rb') as f:
    for row in f:
        word,mark=row.split();nrows+=1;isSym=int(mark)<10;nsyms+=isSym
        zeros=[];idx=word.find(b'0')
        while idx>=0:zeros.append(colex[idx]);idx=word.find(b'0',idx+1)
        assert zeros
        for cat in sectors(profile(zeros)):
            found[cat]+=1;syms[cat]+=isSym
assert (nrows,nsyms)==(420713,897)
assert {k:found[k] for k in expected}==expected,(found,expected)
for cat in expected:assert syms[cat]==sum(v for k,v in nexcluded.items() if cat in sectors(k))
entries=[];total=1
for prof in sorted(mass.keys()|correction.keys()):
    z,sizes=prof;F=faces(sizes)
    # Each bucket has at least its table mass and at least the mass of its
    # separately certified symmetric representatives. Both bound the same total.
    m=max(mass[prof],symmetricMass[prof])
    lower=ceil(F*m+correction[prof]);total+=lower
    if not z:assert lower==14309547
    entries.append(dict(zeros=z,sizes=sizes,F=F,tableMass=str(mass[prof]),usedMass=str(m),
        certifiedSymmetric=ncert[prof],excludedSymmetric=nexcluded[prof],correction=str(correction[prof]),lower=lower))
out=dict(realOrderTypesAtLeast=total,uniform=14309547,nearPencil=1,certifiedSymmetric=len(used),
         excludedSymmetric=len(forbidden),fourIncluded=args.four,
         massTable=args.table.name,massTableSha256=digest(args.table),mergedSha256=digest(sym),
         exclusionsSha256=digest(bad),buckets=entries)
out['nonrealWordsSha256']=digest(args.nonreal_words)
if args.text_exclusions:out['matchingTextExclusionsSha256']=digest(args.text_exclusions)
out['exclusionAudit']={k:{'provedDistinct':found[k],'classifiedNonreal':v,'symmetricJoined':syms[k]} for k,v in expected.items()}
args.out.write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='buckets'})
