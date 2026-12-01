"""Extract observations for selected whole degree buckets of the re-marking census."""
from collections import Counter
import json,sys
from pathlib import Path
def pack(degrees):return sum(n<<(6*i) for i,n in enumerate(sorted(degrees,reverse=True)))
def extract(cache, shapes):
    relevant={pack(r['degrees']) for r in shapes}
    weight=Counter();ordinary=Counter();structural=Counter()
    for path in (cache/'blocks').glob('*.txt'):
        with path.open() as f:
            next(f)
            for row in f:
                h,c,w,o=row.split(); h=int(h,16)
                if h in relevant:
                    weight[h,int(c)]+=int(w);ordinary[h,int(c)]+=int(o)
    for row in (cache/'canonical-marking-counts.txt').read_text().splitlines():
        h,c,w=row.split();h=int(h,16)
        if h in relevant:structural[h,int(c)]=int(w)
    return {f'{h:x}':{str(c):[weight[h,c],ordinary[h,c],structural[h,c]] for c in sorted({h>>(6*i)&63 for i in range(10)})} for h in sorted(relevant)}
if __name__=='__main__':
    source,dest=map(Path,sys.argv[1:]);shapes=json.loads((Path(__file__).parent/'shape-inputs.json').read_text())
    dest.write_text(json.dumps(extract(source,shapes),indent=2)+'\n')
