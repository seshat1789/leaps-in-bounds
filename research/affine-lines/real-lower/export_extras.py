"""Write the two deterministic perturbations and check each target bracket."""

import argparse
from pathlib import Path
from audit_replay import perturb, chirotope


def export(source, output):
    with source.open('rb') as lines, output.open('wb') as target:
        for line in lines:
            i,*coords = map(int,line.split())
            if len(coords)!=54:
                raise ValueError(f'Bad coordinate record {i}')
            left = [tuple(coords[j:j+3]) for j in range(0,27,3)]
            right = [tuple(coords[j:j+3]) for j in range(27,54,3)]
            a,b = perturb(left,i+1000003),perturb(right,i)
            signs = chirotope(left)
            if any(chirotope(p)!=signs for p in (right,a,b)):
                raise ValueError(f'Perturbation changed the signed parent {i}')
            target.write((' '.join(map(str,[i]+[v for p in (a,b) for c in p for v in c]))+'\n').encode())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args()
    export(args.source,args.output)
