"""Reproduce the realizability census when all dependent triples share one point."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from remove_forbidden import filter_records
from weights import weights

HERE=Path(__file__).resolve().parent
EXPECTED={
    2:(5612231,56108530,'11221017/2','21378a3b78350323a8911a3785211c582afca0067df93306e4a729a3ef822a8c'),
    3:(1558380,15580186,'3115867/2','ab9287c301b616a957aadeaa076d86dbda5f2b18299a61697b6480fce267ada3'),
    4:(113814,1136168,'227135/2','1d432672f124a5456ed224d4f7575e577652ed7abdcaae34db3876aedaa6696a'),
}
def compile_tool(csc,dest,*src):
    subprocess.run([csc,'-nologo','-optimize+','-r:System.Numerics.dll','-out:'+str(dest),*src],check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('catalogue-cache','two-obstructions','star-obstructions','cache'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--runner',help='Use mono on Linux')
    p.add_argument('--degree',type=int,choices=(2,3,4),action='append')
    p.add_argument('--independent-enumeration',action='store_true')
    a=p.parse_args()
    cache=a.cache.resolve();cache.mkdir(exist_ok=True,parents=True)
    catalogue=a.catalogue_cache.resolve()
    launch=[a.runner] if a.runner else []
    def run(name,*args):
        subprocess.run([*launch,cache/(name+'.exe'),*map(str,args)],check=True)
    compile_tool(a.csc,cache/'Stars.exe',HERE.parent/'maximum-flat/CountCore.cs',HERE/'Shared.cs')
    compile_tool(a.csc,cache/'Fixed.exe',HERE/'SharedSolver.cs',HERE/'StreamShared.cs')
    compile_tool(a.csc,cache/'Private.exe',HERE/'PrivatePhase.cs',HERE/'PrivateSolver.cs',HERE/'StreamShared.cs')
    compile_tool(a.csc,cache/'Check.exe',HERE/'CheckCoordinates.cs')
    reports={}
    for d in a.degree or (2,3,4):
        receipt={}
        for label in ('negative','positive'):
            prefix=cache/f'{d}-{label}'
            raw,counts,eligible=map(lambda s:Path(str(prefix)+s),('.bin','.txt','-eligible.bin'))
            run('Stars',catalogue,label,raw,counts,d)
            if a.independent_enumeration:
                subprocess.run(['node',HERE/'weighted-check.cjs',catalogue,label,HERE.parent/'long-flat/extensions.cjs',counts,str(d)],check=True)
            if d==2:obstruction=a.two_obstructions/(label+'.bin')
            else:obstruction=a.star_obstructions/f'star{d}-{label}.bin'
            filter_records(raw,obstruction,eligible)
            if label=='negative':
                if eligible.stat().st_size:raise ValueError('Incomplete nonrealizable-parent coverage')
                continue
            expected=EXPECTED[d]
            metric=weights(eligible)
            if (metric['classes'],metric['markings'],metric['mass'])!=expected[:3]:
                raise ValueError(f'Unexpected projective population for degree {d}')
            if hashlib.sha256(eligible.read_bytes()).hexdigest()!=expected[3]:
                raise ValueError('Unexpected signed class stream')
            passes=[('Fixed',5,13579)]
            if d==2:passes.append(('Private',24,13579))
            passes.append(('Fixed',{2:1200,3:400,4:2400}[d],60013))
            current=eligible;accepted=0
            for step,(solver,attempts,seed) in enumerate(passes,1):
                coords=cache/f'{d}-{step}.witness';pending=cache/f'{d}-{step}.remaining'
                parents=catalogue/'positive-parents.txt'
                run(solver,parents,current,coords,pending,attempts,2147483647,seed)
                run('Check',parents,current,coords,pending)
                count=(current.stat().st_size-pending.stat().st_size)//22
                receipt[str(step)]=dict(verified=count,coordinate_stream_sha256=hashlib.sha256(coords.read_bytes()).hexdigest())
                accepted+=count;current=pending
            if current.stat().st_size or accepted!=expected[0]:
                raise ValueError('Some input classes still require a witness')
            receipt.update(metric)
        reports[str(d)]=receipt
    print(json.dumps(reports,indent=2))
    (cache/'result.json').write_text(json.dumps(reports,indent=2)+'\n')

if __name__=='__main__':main()
