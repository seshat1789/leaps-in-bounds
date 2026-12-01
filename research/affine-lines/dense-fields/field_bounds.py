"""Transfer the independently verified non-Perles field obstructions into the global bounds."""
import argparse
import json
from pathlib import Path

def read(path):
    return json.loads(path.read_text())

def main():
    here=Path(__file__).resolve().parent
    root=here.parent
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--siblings',type=Path,default=root)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    r=a.siblings
    perles=read(r/'perles-extensions/abstract/reference.json')['necessarilyIrrational']
    sector=read(here/'solve/summary.json')
    split=[sector['overlapPerles'][j]+sector['newIrrational'][j] for j in range(3)]
    if split!=sector['irrational']:raise ValueError('Signed overlap does not partition dense irrational types')
    per=[perles[k] for k in ('projective','markings','chamberOrbits')]
    new=sector['newIrrational']
    total=[x+y for x,y in zip(per,new)]
    old=[read(r/'four-triple-lift/reference.json')['nine'],read(r/'real-order-types/reference.json')['lower']]
    upper=[read(r/'ten-point-specializations/reference.json')['upperAfter'],read(r/'real-order-types/reference.json')['upper']]
    result={'necessarily_irrational_union':total}
    for j,key in enumerate(('nine_affine_lines','ten_planar_points')):
        result[key]={'real':[old[j]+new[j+1],upper[j]],
                     'rational':[old[j]-per[j+1],upper[j]-total[j+1]]}
    if a.out:a.out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
