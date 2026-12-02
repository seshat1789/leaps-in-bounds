import argparse,hashlib,itertools,json,lzma
from pathlib import Path
w=Path(__file__).parent.resolve()
parser=argparse.ArgumentParser()
parser.add_argument('catalogue_xz',type=Path)
parser.add_argument('--join',type=Path,help='Optional unsigned status join')
parser.add_argument('--complex',type=Path,help='Optional complex-only sector coordinate file')
p=parser.parse_args();raw=p.catalogue_xz.read_bytes()
if hashlib.sha256(raw).hexdigest()!='5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49':raise ValueError('Mismatch in Matsumoto catalogue')
src=lzma.decompress(raw).decode('ascii').splitlines();maps=json.loads((w/'catalogue-map.json').read_bytes())
keys={r['shape'] for r in json.loads((w/'models.json').read_bytes())}
if len(keys)!=len(maps) or {s for s,i,perm,status in maps}!=keys:raise ValueError('Coordinate set mismatch')
plain=list(itertools.combinations(range(10),3));colex=sorted(plain,key=lambda t:t[::-1])
for s,i,perm,status in maps:
 if sorted(perm)!=list(range(10)):raise ValueError('Invalid relabeling')
 row=src[i]
 mask=sum(1<<j for j,t in enumerate(plain) if row[colex.index(tuple(sorted(perm[a] for a in t)))]=='0')
 if mask!=int(s,16):raise ValueError('Incompatible catalogue label order')
if p.join:
 join=json.loads(p.join.read_bytes())
 a={s for s,v in join.items() if v['status']=='real'}
 if len(a)!=45 or a!={s for s,i,perm,status in maps if status=='real'}:raise ValueError('Earlier 45-shape sector mismatch')
if p.complex:
 a={r['shape'] for r in json.loads(p.complex.read_bytes())}
 if len(a)!=77 or a!={s for s,i,perm,status in maps if status=='unorientable'}:raise ValueError('77-shape complex sector mismatch')
print('Verified all 122 original catalogue row indices and label permutations.')
