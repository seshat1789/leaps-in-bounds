"""Subtract the hereditary irrational lower bounds from the reviewed real upper bounds."""
import argparse
import json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('symmetry_reference',type=Path)
p.add_argument('lift_reference',type=Path)
a=p.parse_args()
upper=json.loads(a.symmetry_reference.read_text())
low=json.loads(a.lift_reference.read_text())['irrational_transfer']['irrational_marked_lower']
out={}
for n,count in zip((10,11,12),low,strict=True):
    real=upper[str(n)]['upper']
    out[n]=dict(real=real,irrational_lower=count,rational=real-count)
print(json.dumps(out,indent=2))
