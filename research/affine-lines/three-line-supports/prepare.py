import itertools,json,sys
from pathlib import Path
from functools import lru_cache
I=set(range(9));T=sorted(itertools.combinations(I,3),key=lambda tr:tr[::-1]);pairs=sorted(itertools.combinations(I,2),key=lambda tr:tr[::-1])
@lru_cache(maxsize=16384)
def patterns(pat):
 rows={q:set(q) for q in pairs}
 for t,s in zip(T,pat):
    if s==48:
        for i,j in itertools.combinations(t,2):rows[i,j].update(t)
 flats={frozenset(s) for s in rows.values()};fours=[s for s in flats if len(s)==4]
 if len(fours)<2 or any(len(s)>4 for s in flats):return []
 if sys.argv[3]=='disjoint':return [[]] if any(not a&b for a,b in itertools.combinations(fours,2)) else []
 opts=set()
 for A,B in itertools.combinations(fours,2):
  for C in flats:
   if len(C)!=3 or A|B|C!=I:continue
   opts.add(''.join('0' if {i,j}<=C else '1' for i,j in pairs))
 # Additional new incidences allowed; must not extend an existing four.
 return [sorted(j for j,ch in enumerate(opt) if ch=='0') for opt in opts]
cache=Path(sys.argv[1]);out=(Path(sys.argv[2])/'parents.jsonl').open('w');n=0
for side in ('positive','negative'):
 for word in (cache/(side+'-parents.txt')).read_bytes().splitlines():
    if word.count(b'0')<8:continue
    targets=patterns(word.translate(bytes.maketrans(b'+-',b'11')))
    if targets:print(json.dumps([word.decode(),targets]),file=out);n+=1
print(n,'selected')
