"""Replay the complete abstract ten-point incidence weight-eight census."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
p=argparse.ArgumentParser(description=__doc__)
for name in ['out','cache','siblings','historical']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--csc',default='csc');p.add_argument('--runner',help='Use mono with mcs')
a=p.parse_args()
here=Path(__file__).resolve().parent
out=a.out.resolve();out.mkdir(exist_ok=True,parents=True)
cache=a.cache.resolve();siblings=a.siblings.resolve()
for name,expected in json.loads((here/'dependencies.json').read_text()).items():
    assert hashlib.sha256((siblings/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==expected,name
historic=a.historical.resolve()
assert hashlib.sha256(historic.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='7e8e5badf31471a23d8131572cb9573393074cb3025d3c8e8ad0c87cce2deda6'
env=dict(os.environ,CENSUS_SIBLINGS=str(siblings))
def run(*args,**kwargs):subprocess.run(list(map(str,args)),check=True,env=env,**kwargs)
run(sys.executable,here/'prepare.py',out,8,cache/'positive-parents.txt',cache/'negative-parents.txt')
run('node','--max-old-space-size=4096',here/'census.cjs',out)
run('node',here/'historical.cjs',historic,out/'historic-keys.txt')
(out/'finished').touch()
with TemporaryDirectory() as temp:
    tmp=Path(temp)
    for name in ['AllDeletions','Independent']:
        run(a.csc,'-nologo','-optimize+','-out:'+str(tmp/(name+'.exe')),here/(name+'.cs'))
    for side in ['positive','negative']:
        run(*([a.runner] if a.runner else []),tmp/'AllDeletions.exe',9,cache/(side+'-parents.txt'),out/(side+'-counts.txt'),0,999999,8)
    run(sys.executable,here/'stream_frame.py',out,*([a.runner] if a.runner else []),tmp/'Independent.exe')
run(sys.executable,here/'summarize.py',out,cache,siblings/'remarking')
assert json.loads((here/'expected.json').read_text())==json.loads((out/'reference.json').read_text())
