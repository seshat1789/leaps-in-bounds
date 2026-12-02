"""Replay signed weight-ten or weight-eleven classification from public parent and action files."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--weight',required=True,type=int,choices=[10,11])
for k in ['parents','output']:p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--historical',type=Path,help='Optional historical nonreal-words.txt')
p.add_argument('--csc',default='csc');p.add_argument('--runner',help='Use mono with mcs')
a=p.parse_args();here=Path(__file__).resolve().parent;output=a.output.resolve();output.mkdir(parents=True,exist_ok=True)
cache=a.parents.resolve();expected=json.loads((here/'expected.json').read_text())[str(a.weight)]
for filename,digest in json.loads((here/'dependencies.json').read_text()).items():
    source=(here.parent/filename).read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(source).hexdigest()!=digest:raise ValueError('Unexpected public sibling '+filename)
def run(*cmd):subprocess.run(list(map(str,cmd)),check=True)
run(sys.executable,here/'prepare.py',output,a.weight,cache/'positive-parents.txt',cache/'negative-parents.txt')
run('node',here/'census.cjs',output)
with TemporaryDirectory() as work:
    for name,file in [('AllDeletions',here/'AllDeletions.cs'),('Independent',here.parent/'ten-point-order-types/Independent.cs')]:
        run(a.csc,'-nologo','-optimize+','-out:'+str(Path(work)/(name+'.exe')),file)
    def native(name,*argv):run(*([a.runner] if a.runner else []),Path(work)/(name+'.exe'),*argv)
    for side in ['positive','negative']:
        native('AllDeletions',9,cache/(side+'-parents.txt'),output/(side+'-counts.txt'),0,999999,a.weight)
    run(sys.executable,here/'check.py',cache,output)
    run(sys.executable,here/'control.py',output)
    native('Independent',output/'control.txt')
report=json.loads((output/'reference.json').read_text())
assert report=={k:v for k,v in expected.items() if k not in ('shapes','historic')}
run(sys.executable,here/'shapes.py',output)
assert len((output/'shapes.txt').read_text().splitlines())==expected['shapes']
if a.historical:
    data=a.historical.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()=='7e8e5badf31471a23d8131572cb9573393074cb3025d3c8e8ad0c87cce2deda6'
    run('node',here/'historic.cjs',a.historical.resolve(),output)
    assert json.loads((output/'joins.json').read_text())['summary']['historic']==expected['historic']
print(f'Verified incidence weight {a.weight}.')
