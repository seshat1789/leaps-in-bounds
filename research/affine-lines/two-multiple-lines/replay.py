"""Verify the exact counts of configurations with at most two multiple lines."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
from census import compute

HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('catalogue','long-classes','cache'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--runner',help='Use mono with mcs')
    a=p.parse_args()
    root=HERE.parent
    counts=compute(a.long_classes,json.loads((root/'four-three/reference.json').read_text()),
                   json.loads((root/'double-four/reference.json').read_text()))
    expected=json.loads((HERE/'reference.json').read_text())
    if counts!=expected:raise ValueError('Signed incidence rows disagree')
    cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    exe=cache/'Control.exe'
    subprocess.run([a.csc,'-nologo','-optimize+','-out:'+str(exe),root/'maximum-flat/CountCore.cs',HERE/'TwoLines.cs'],check=True)
    control=Counter()
    for tag in ('positive','negative'):
        dst=cache/(tag+'.txt')
        subprocess.run(([a.runner] if a.runner else [])+[exe,a.catalogue.resolve(),tag,dst],check=True)
        for line in dst.read_text().splitlines():
            m,n,c,v=map(int,line.split());control[m,n,c]+=v
    # The unique near-pencil marking with a nonspanning deletion.
    control[9,0,0]+=1
    combined={(r['larger'],r['smaller'],int(r['shared'])):sum(r['counts'][2:]) for r in counts['rows']}
    if control!=combined:raise ValueError('Independent marked-extension census disagrees')
    (cache/'result.json').write_text(json.dumps(counts,indent=2)+'\n')
    print('Independent abstract markings:',sum(control.values()),'in',len(control),'incidence rows')
    print('Rational and nonreal projective types; rational and nonreal affine markings:',counts['total'])
if __name__=='__main__':main()
