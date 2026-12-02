import sys,json
from pathlib import Path
from collections import Counter
base=Path(sys.argv[1])
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'remarking'))
from structure import canon
T=[(a,b,c) for c in range(10) for b in range(c) for a in range(b)]
from functools import lru_cache
@lru_cache(maxsize=60000)
def shape_for(z):return '%030x'%canon([t for t,sign in zip(T,z) if sign=='0'])[0]
out=Counter()
with (base/'shape-map.jsonl').open('w',newline='\n') as f:
    for s in (base/'classes.jsonl').open():
        r=json.loads(s);shape=shape_for(r['word'].replace('+','1').replace('-','1'))
        out[shape]+=1;f.write(json.dumps({'key':r['key'],'shape':shape})+'\n')
(base/'shapes.txt').write_bytes(('\n'.join(sorted(out))+'\n').encode())
print(len(out),'shapes')

