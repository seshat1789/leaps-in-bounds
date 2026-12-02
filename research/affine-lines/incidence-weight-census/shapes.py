import sys,json
from pathlib import Path
from collections import Counter
base=Path(sys.argv[1])
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'remarking'))
from structure import canon
T=[(a,b,c) for c in range(10) for b in range(c) for a in range(b)]
out=Counter()
with (base/'shape-map.jsonl').open('w',newline='\n') as f:
    for s in (base/'classes.jsonl').read_text().splitlines():
        r=json.loads(s);shape='%030x'%canon([t for t,sign in zip(T,r['word']) if sign=='0'])[0]
        out[shape]+=1;f.write(json.dumps({'key':r['key'],'shape':shape})+'\n')
(base/'shapes.txt').write_bytes(('\n'.join(sorted(out))+'\n').encode())
print(len(out),'shapes')
