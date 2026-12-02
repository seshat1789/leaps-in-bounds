"""Run the aggregate, flat-profile bins and independent geometric controls, verifying all published receipts."""
import argparse,json,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
for name in ['cache','occupancy','output']:p.add_argument(name,type=Path)
a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=True,parents=True)
def run(script,*args):subprocess.run([sys.executable,str(here/script),*map(str,args)],check=True,cwd=out)
run('bounds.py',a.cache.resolve(),a.occupancy.resolve(),out/'result.json')
run('bins.py',a.cache.resolve(),a.occupancy.resolve(),out/'result.json',out/'flat-bins.json')
run('control.py',out/'geometric-control.json')
for generated,reference in [('result.json','final.json'),('flat-bins.json','flat-bins.json'),('geometric-control.json','geometric-control.json')]:
    assert json.loads((out/generated).read_text())==json.loads((here/reference).read_text()),generated
print('Verified all three published receipts.')
