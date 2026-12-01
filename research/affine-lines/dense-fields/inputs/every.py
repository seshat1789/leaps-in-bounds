"""Prune a necessary incidence list by requiring every deletion to have a real nine-parent."""
from pathlib import Path
from itertools import combinations
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent.parent/'remarking'))
from structure import canon,TRIPS,OLD
patterns={w.translate(str.maketrans('+-','11')) for w in Path(sys.argv[1]).read_text().splitlines()}
# Add one distinguished isolated dummy to each old nine-label hypergraph. Matching
# augmented graphs implies matching originals: all isolated labels are twins.
parents={canon([t for t,s in zip(OLD,w) if s=='0'])[0] for w in patterns if w.count('0')>=8}
good=[]
for s in (here/'shape-hex.txt').read_text().splitlines():
    k=int(s,16); E=[t for j,t in enumerate(TRIPS) if k>>j&1]
    if all(canon([t for t in E if i not in t])[0] in parents for i in range(10)):good.append(s)
known=set((here/'shape-hex.txt').read_text().splitlines())-set((here/'without-known-witness.txt').read_text().splitlines())
assert known<=set(good)
for name,rows in [('all-deletions.txt',good),('unknown-all-deletions.txt',sorted(set(good)-known))]:
    (here/name).write_bytes(('\n'.join(rows)+'\n').encode())
print(len(good),len(good)-len(known))

