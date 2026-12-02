"""Classify signed ten-point types supported by three projective lines."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
from collections import Counter
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('family',choices=['covered','disjoint'])
for n in ['cache','siblings','historical','output']:p.add_argument(n,type=Path)
a=p.parse_args();here=Path(__file__).resolve().parent;o=a.output.resolve();o.mkdir(exist_ok=True,parents=True)
cache=a.cache.resolve();env=dict(os.environ,CENSUS_SIBLINGS=str(a.siblings.resolve()))
def pin(p,s):assert hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==s,p
for side,digest in [('positive','57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd'),('negative','5a09b12d4634abaf9fe50cbbf530e6d9fb444021dc8beb41a51e201bfa87ba5b')]:
 pin(cache/(side+'-parents.txt'),digest)
for n,digest in json.loads((here/'dependencies.json').read_text()).items():
 if n.endswith('.cjs'):pin(a.siblings/n,digest)
historical=a.historical.resolve();pin(historical,'7e8e5badf31471a23d8131572cb9573393074cb3025d3c8e8ad0c87cce2deda6')
def run(*cmd):subprocess.run(list(map(str,cmd)),check=True,env=env)
run(sys.executable,here/'prepare.py',cache,o,a.family)
run('node',here/'census.cjs',o,a.family)
run('node',here/'hist.cjs',historical,o/'historical.txt',a.family)
if a.family=='disjoint':
 run(sys.executable,here/'three-lines.py',o)
 run(sys.executable,here/'verify.py',o)
 assert json.loads((o/'reference.json').read_text())==json.loads((here/'disjoint-reference.json').read_text())
else:
 run(sys.executable,here/'classify.py',o)
 bad=set();tot=Counter()
 for r,f in zip(map(json.loads,(o/'classes.jsonl').open()),map(json.loads,(o/'fields.jsonl').open()),strict=True):
  assert r['key']==f['key']
  if not f['points']:bad.add(f['key'])
  label=f["kind"]+('/rational' if f['points'] else '/nonreal')
  for k,v in [('classes',1),('marks',r['marks']),('chambers',r['orbits'])]:tot[label+' '+k]+=v
 assert bad==set((o/'historical.txt').read_text().split())
 assert dict(tot)==json.loads((here/'covered-reference.json').read_text())
print('Verified',a.family)
