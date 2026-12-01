"""List four-triple incidence hypergraphs on ten points up to relabeling."""
import itertools
from functools import lru_cache
import json
from pathlib import Path
LINES=range(4)
PERMS=list(itertools.permutations(LINES))
def perm_mask(m,p):return sum(1<<p[i] for i in LINES if m>>i&1)
@lru_cache(maxsize=None)
def canonical(masks):return min(tuple(sorted(perm_mask(m,p) for m in masks)) for p in PERMS)
def shapes():
    multi=[m for m in range(1,16) if m.bit_count()>1]
    configs={}
    for n in range(7):
        for selected in itertools.combinations(multi,n):
            if any((a&b).bit_count()>1 for a,b in itertools.combinations(selected,2)):continue
            private=[3-sum(m>>i&1 for m in selected) for i in LINES]
            if min(private)<0:continue
            active=list(selected)+[1<<i for i in LINES for _ in range(private[i])]
            if len(active)>10:continue
            masks=canonical(tuple(sorted(active+[0]*(10-len(active)))))
            if masks in configs:continue
            lines=[[j for j,m in enumerate(masks) if m>>i&1] for i in LINES]
            axes=[(a,b) for a,b in itertools.combinations(range(10),2) if not masks[a]&masks[b]]
            cover=max((masks[a]|masks[b]).bit_count() for a,b in axes)
            id=''.join(format(m,'x') for m in masks)
            configs[masks]=dict(id=id,lines=lines,axes_cover=cover,free=masks.count(0),degrees=sorted((m.bit_count() for m in masks),reverse=True))
    return [configs[k] for k in sorted(configs)]
if __name__=='__main__':
    result=shapes()
    (Path(__file__).parent/'shapes.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in result:print(r['id'],r['axes_cover'],r['free'],''.join(map(str,r['degrees'])),str(r['lines']))
    print(len(result),'shapes')
