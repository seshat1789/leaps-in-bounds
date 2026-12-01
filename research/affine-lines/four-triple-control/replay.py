"""Classify every horizon marking from the FMM-derived signed-parent and action cache."""
from pathlib import Path
import argparse,subprocess,sys,json
from itertools import zip_longest
HERE=Path(__file__).parent.resolve()
def main(a):
    w=a.cache.resolve();cat=a.catalogue.resolve();w.mkdir(parents=True,exist_ok=True)
    exe=w/'Control.exe'
    def run(*cmd):subprocess.run(cmd,check=True)
    run(sys.executable,HERE/'lookup.py',w)
    run(a.csc,'-optimize+','-out:'+str(exe),HERE/'CountCore.cs',HERE/'FourControl.cs')
    lead=[a.runner] if a.runner else []
    run(*lead,exe,w/'lookup.txt',cat,'negative',w/'negative.txt')
    chunks=w/'chunks';chunks.mkdir(exist_ok=True)
    for start in range(0,460779,8192):
        target=chunks/f'{start:06}.txt'
        if target.exists():continue
        tmp=target.with_suffix('.tmp')
        run(*lead,exe,w/'lookup.txt',cat,'positive',tmp,str(start),str(min(start+8192,460779)))
        tmp.replace(target)
    run(sys.executable,HERE/'audit.py',w,cat)
    sparse=w/'Sparse.exe'
    run(a.csc,'-optimize+','-out:'+str(sparse),HERE/'CountCore.cs',HERE/'TripleCount.cs')
    checks=json.loads((HERE/'scalar-reference.json').read_text())
    for tag in ('positive','negative'):
        path=w/('sparse-'+tag+'.txt');run(*lead,sparse,'9',cat,tag,'4',path)
        paths=sorted(chunks.glob('*.txt')) if tag=='positive' else [w/'negative.txt']
        def stream():
            for f in paths:
                with f.open() as fp:yield from fp
        sums=[0]*5;rows=0
        with path.open() as scalar:
            for arow,brow in zip_longest(stream(),scalar):
                arow=list(map(int,arow.split()));brow=list(map(int,brow.split()))
                assert arow[0]==brow[0] and sum(arow[17:])==brow[-1]
                for i,y in enumerate(brow[1:]):sums[i]+=y
                rows+=1
        assert sums==checks[tag]['totals'] and rows==checks[tag]['rows']
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--catalogue',type=Path,required=True);p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--runner');main(p.parse_args())
