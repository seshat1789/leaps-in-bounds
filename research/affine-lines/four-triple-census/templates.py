from pathlib import Path
from itertools import permutations,product
import sys
from shapes import shapes as shape_list
here=Path(__file__).parent
shapes=shape_list()
with Path(sys.argv[1]).open('w') as out:
    for shape in shapes:
        masks=[int(c,16) for c in shape['id']]
        blocks={m:[i for i,x in enumerate(masks) if m==x] for m in set(masks)}
        actions=[]
        for perm in permutations(range(4)):
            trans=lambda m:sum(1<<perm[j] for j in range(4) if (m>>j)&1)
            mapped=[trans(m) for m in masks]
            if sorted(mapped)!=masks:continue
            for choices in product(*(permutations(blocks[trans(m)]) for m in blocks)):
                a=[0]*10
                for block,images in zip(blocks.values(),choices):
                    for j,k in zip(block,images):a[j]=k
                actions.append(tuple(a))
        assert len(actions)==len(set(actions))
        maxd=max(m.bit_count() for m in masks)
        orbits=[sorted({p[i] for p in actions}) for i,m in enumerate(masks) if m.bit_count()==maxd]
        orbit=min(orbits,key=lambda o:(len(o),o))
        print(shape['id'],''.join(str(i) for i in orbit),' '.join(''.join(map(str,p)) for p in actions),file=out)
