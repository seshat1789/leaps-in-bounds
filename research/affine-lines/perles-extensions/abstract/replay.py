"""Replay signed abstract extensions and optionally reconcile the exact field witnesses."""
import argparse,hashlib,json,subprocess
from pathlib import Path
w=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('exclusions',type=Path);p.add_argument('--witnesses',type=Path)
p.add_argument('--csc',default='csc');p.add_argument('--runner')
a=p.parse_args()
for script,args in [('enumerate.cjs',[]),('frame-audit.cjs',[]),('overlap.cjs',[a.exclusions])]:
 subprocess.run(['node',w/script,*args],check=True)
rows=[json.loads(line) for line in (w/'types.jsonl').read_text().splitlines()]
control=w/'chamber-control.txt';control.write_bytes(''.join(f"{r['word']} {r['g']} {r['F']} {r['orbits']}\n" for r in rows).encode())
exe=w/'Independent.exe';subprocess.run([a.csc,'-nologo','-optimize+','-out:'+str(exe),w/'Independent.cs'],check=True)
subprocess.run(([a.runner] if a.runner else [])+[exe,control],check=True)
old=set(json.loads((w/'overlap.json').read_text())['old'])
def totals(selected):
 return {'projective':len(selected),'markings':sum(r['marks'] for r in selected),'chamberOrbits':sum(r['orbits'] for r in selected)}
result={'abstract':totals(rows),'historicalNonreal':totals([r for r in rows if r['key'] in old]),'labelledSuffixes':220,'perlesParentFMMIndex':456115}
if a.witnesses:
 anti=str.maketrans('+-','-+')
 def norm(s):return min(s,s.translate(anti))
 real={norm(json.loads(line)['suffix']) for line in a.witnesses.read_text().splitlines()}
 suffixes={norm(s):k for s,k in (l.split() for l in (w/'extensions.tsv').read_text().splitlines())}
 assert len(suffixes)==220 and len(real)==206 and real<=suffixes.keys()
 accepted={suffixes[s] for s in real};rejected={suffixes[s] for s in suffixes.keys()-real}
 assert accepted.isdisjoint(rejected) and rejected==old
 result.update(realSuffixes=len(real),rejectedSuffixes=len(suffixes)-len(real),necessarilyIrrational=totals([r for r in rows if r['key'] in accepted]),newNonreal=0)
result['sha256']={f:hashlib.sha256((w/f).read_bytes()).hexdigest() for f in ('types.jsonl','extensions.tsv','overlap.json','chamber-control.txt')}
(w/'reference.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
