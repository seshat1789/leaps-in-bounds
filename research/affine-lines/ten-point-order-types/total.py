"""Reconcile connected symmetry mass and the exact acyclic order-type count."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path

def total(source,identity,audit):
    seen=set();groups=Counter();defect=Fraction(0);correction=Fraction(0)
    fp2_mass=Fraction(0);fp5_mass=Fraction(0)
    per_degree={}
    with source.open() as stream,audit.open('w') as control:
        for line in stream:
            row=json.loads(line)
            k,group,faces,orbits=(row[x] for x in ('key','g','F','orbits'))
            if group<=1 or k in seen:raise ValueError('Trivial or duplicate signed class')
            seen.add(k);groups[group]+=1
            defect+=1-Fraction(1,group);correction+=orbits-Fraction(faces,group)
            fp2_mass+=Fraction(row['fp2'],group);fp5_mass+=Fraction(row['fp5'],group)
            degree=row['word'].count('0');per_degree[degree]=per_degree.get(degree,0)+1
            control.write(f"{row['word']} {group} {faces} {orbits}\n")
    e=json.loads(identity.read_text())['10']
    if defect!=Fraction(e['connectedDefect']):
        raise ValueError(f'Unreconciled projective symmetry mass {Fraction(e["connectedDefect"])-defect}')
    count=Fraction(e['connectedIdentity'])+correction+e['nearOrbits']
    if count.denominator!=1:raise ValueError('Nonintegral tope count')
    return dict(order_types=int(count),connected_projective_symmetry_classes=len(seen),
                group_orders=dict(sorted(groups.items())),uniform_symmetric=per_degree.get(0,0),
                connected_identity=e['connectedIdentity'],projective_defect=str(defect),nonidentity_topes=str(correction),
                fixed_free_involutions=str(fp2_mass),fixed_free_order_five=str(fp5_mass),near_pencil=e['nearOrbits'])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('merged','identity','audit','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    result=total(a.merged,a.identity,a.audit)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
