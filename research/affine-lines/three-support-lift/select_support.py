import itertools,json,sys,subprocess
from fractions import Fraction as Q
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(description="Aggregate the signed support catalogues by incidence shape")
for key in ('covered','disjoint','remarking','pencil','prior_mass','output'):
    parser.add_argument(key,type=Path)
args=parser.parse_args()
w=args.output.resolve()
w.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(args.remarking.resolve()))
from structure import canon
T=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1])
@lru_cache(maxsize=None)
def shape(zeros):
    edges=[T[j] for j in zeros]
    flats=defaultdict(set)
    for t in edges:
        for p in itertools.combinations(t,2):flats[p].update(t)
    sizes=tuple(sorted((len(f) for f in set(map(frozenset,flats.values()))),reverse=True))
    return canon(edges)[0],sizes
def read(p):return {r['key']:r for r in map(json.loads,p.open())}
unique={};overlap=[]
for folder in (args.covered,args.disjoint):
    fields=read(folder/'fields.jsonl')
    for key,r in read(folder/'classes.jsonl').items():
        f=fields[key]
        if f['kind']=='nonreal' or ('points' in f and not f['points']):continue
        if key in unique:
            assert all(r[j]==unique[key][j] for j in ('g','marks','F','orbits'));overlap.append(key)
        unique[key]=r
assert len(overlap)==1859 and len(unique)==3096+55795-1859
old={int(k,16):Q(int(n),int(d)) for k,n,d in map(str.split,args.prior_mass.open())}
out={};sym=[];sel={};profiles=Counter();count=Counter()
for key,r in unique.items():
    k,sizes=shape(tuple(i for i,v in enumerate(r['word']) if v=='0'))
    weight=sum(x-2 for x in sizes)
    if weight>=8 or len(sizes)<=2:
        count['already_complete']+=1;continue
    count['selected']+=1
    v=out.setdefault(k,dict(sizes=sizes,mass=Q(),correction=Q(),mark_degrees=Counter(),chambers=0,marks=0,classes=0))
    v['mass']+=Q(1,r['g']);v['correction']+=r['orbits']-Q(r['F'],r['g'])
    v['marks']+=r['marks'];v['classes']+=1;v['chambers']+=r['orbits']
    sel[key]=k
    if r['g']>1:sym.append(r)
    else:
        deg=Counter(p for i,t in enumerate(T) if r['word'][i]=='0' for p in t)
        v['mark_degrees'].update(deg[p] for p in range(10))
(w/'symmetric.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in sym))
subprocess.run(['node',Path(__file__).with_name('degrees.cjs'),w/'symmetric.jsonl',w/'degrees.json',args.pencil.resolve()],check=True)
for key,ds in json.loads((w/'degrees.json').read_text()).items():out[sel[key]]['mark_degrees'].update(ds)
for k,v in out.items():
    assert sum(v['mark_degrees'].values())==v['marks'] and v['mass']>=old[k]
    v['old_mass']=str(old[k]);v['mass']=str(v['mass']);v['correction']=str(v['correction'])
out={f'{k:x}':v for k,v in out.items()}
(w/'selected.json').write_text(json.dumps(out,indent=2)+'\n');print(count,len(out),len(sym))
