import itertools,json
from functools import lru_cache
from collections import defaultdict
from bounds import T,check_inputs,moments,stats
from collections import Counter
from pathlib import Path
@lru_cache(maxsize=16384)
def longest(pat):
    weights=Counter()
    for tr,val in zip(T,pat):
        if val==48:
            for pair in itertools.combinations(tr,2):weights[pair]+=1
    return 2+max(weights.values(),default=0)
import sys
cache=Path(sys.argv[1]);occupancy=Path(sys.argv[2])
check_inputs(cache,occupancy)
groups={int(i):int(g) for i,g,_ in map(str.split,(cache/'positive-actions.txt').open())}
bins={i:defaultdict(lambda:[0,0]) for i in [10,11,12]}
with occupancy.open() as inp,(cache/'positive-parents.txt').open('rb') as words:
 for i,(l,word) in enumerate(zip(inp,words,strict=True)):
    idx,e,f,s=map(int,l.split());assert i==idx
    pat=word.strip().translate(bytes.maketrans(b'+-',b'11'))
    L,V,H,B=stats(pat);ell=longest(pat);g=groups.get(i,1)
    for n,levels in bins.items():
        h=moments(e,f,s,L,V,H,B,n-9,2)
        levels[ell][0]+=h;levels[ell][1]+=h*(144//g)
ref=json.loads(Path(sys.argv[3]).read_text())['intervals']
for n,tab in bins.items():
 assert sum(v[0] for v in tab.values())==ref[str(n)]['raw']
 assert sum(v[1] for v in tab.values())==ref[str(n)]['weighted']
Path(sys.argv[4]).write_text(json.dumps(bins,indent=2)+'\n')
