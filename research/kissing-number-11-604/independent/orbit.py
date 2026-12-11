from reconstruct import *
choices={tuple(r) for c in select() for r in permutations(c)}
base=min(choices); orbit=set(); stabilizer=[]
for perm in permutations(range(4)):
 for flips in product((0,1),repeat=4):
    a={pairs[i][s]:pairs[perm[i]][s^flips[i]] for i in range(4) for s in (0,1)}
    action=[triples.index(tuple(sorted(a[x] for x in t))) for t in triples]
    y=tuple(sum(1<<action[i] for i in range(len(triples)) if l>>i&1) for l in base)
    orbit.add(y)
    if base==y:stabilizer.append([a[i] for i in range(8)])
assert orbit==choices
assert len(orbit)*len(stabilizer)==384
print('ordered choices',len(choices),'single head-coordinate orbit',len(orbit),'stabilizer',len(stabilizer))
(p/'orbit.json').write_text(json.dumps({'ordered_choices':len(choices),'orbit_size':len(orbit),'head_permutation_stabilizer':stabilizer},indent=2))
