"""Rebuild the path replay's upstream sign, group and obstruction inputs from authenticated sources."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import importlib.util
import subprocess
import sys

p=ArgumentParser(description=__doc__)
for name in ('positive','negative','seed-proofs','abstract-package','three-obstructions','proof-code','canonicalizer','out'):
    p.add_argument('--'+name,required=True,type=Path)
a=p.parse_args()
catalogue=a.out/'catalogue';catalogue.mkdir(exist_ok=True,parents=True)
spec=importlib.util.spec_from_file_location('upstream_abstract_census',a.abstract_package/'replay.py')
upstream=importlib.util.module_from_spec(spec);spec.loader.exec_module(upstream)
triples=sorted(combinations(range(9),3),key=lambda t:t[::-1])
for side in ('positive','negative'):
    source=upstream.acquire(side,getattr(a,side),catalogue)
    rows=source.read_bytes().splitlines();ids=[]
    for i,word in enumerate(rows):
        if side=='negative' or (word.count(b'0')==2 and set(triples[word.index(b'0')]).isdisjoint(triples[word.rindex(b'0')])):
            ids.append(i)
    compact=catalogue/f'{side}-focused.txt';actions=catalogue/f'{side}-local-actions.txt'
    compact.write_bytes(b'\n'.join(rows[i] for i in ids)+b'\n')
    subprocess.run(['node',a.abstract_package/'actions.cjs','9',compact,actions],check=True)
    remapped=[]
    for line in actions.read_text().splitlines():
        if line.strip():
            idx,rest=line.split(' ',1);remapped.append(f'{ids[int(idx)]} {rest}')
    (catalogue/f'{side}-actions.txt').write_text('\n'.join(remapped)+'\n')
subprocess.run([sys.executable,'-B',a.three_obstructions,'--seeds',a.seed_proofs,
                '--cache',a.out/'seeds','--proof-code',a.proof_code,'--canonical',a.canonicalizer],check=True)
