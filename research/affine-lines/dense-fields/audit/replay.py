"""Run the independent field, incidence, and chamber audits on regenerated sibling data."""
from pathlib import Path
import argparse,subprocess,sys
def main():
    here=Path(__file__).parent.resolve()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solve',type=Path,default=here.parent/'solve')
    p.add_argument('--abstract',type=Path,default=here.parent/'abstract')
    p.add_argument('--perles',type=Path,default=here.parent.parent/'perles-extensions/abstract')
    p.add_argument('--csc',default='csc');p.add_argument('--runner')
    a=p.parse_args();solve,abstract,perles=[q.resolve() for q in (a.solve,a.abstract,a.perles)]
    def run(*cmd):subprocess.run(list(map(str,cmd)),check=True)
    run(sys.executable,here/'verify.py',solve/'results.jsonl')
    run(sys.executable,here/'full.py',solve)
    run(sys.executable,here/'deletions.py',solve/'all-real.jsonl')
    controls=here/'full-controls.txt'
    run('node',here/'full-frame.cjs',perles/'frame.cjs',here/'all-checked.jsonl',solve/'all-real.jsonl',
        solve/'nonreal.jsonl',abstract/'classes.jsonl',perles/'types.jsonl',abstract/'joins.json',controls)
    exe=here/'Independent.exe'
    run(a.csc,'-nologo','-optimize+','-out:'+str(exe),perles/'Independent.cs')
    run(*([a.runner] if a.runner else []),exe,controls)
if __name__=='__main__':main()
