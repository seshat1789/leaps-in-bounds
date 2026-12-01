"""Reproduce the abstract three-triple path census, then check every available coordinate witness."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import hashlib,json,subprocess
from pathlib import Path

HERE=Path(__file__).parent.resolve()
def digest(path):
    with path.open('rb') as f:
        h=hashlib.sha256()
        while chunk:=f.read(1048576):h.update(chunk)
    return h.hexdigest()

def filter_data(cache,side):
    buf=(cache/f'forbidden-{side}.bin').read_bytes()
    assert len(buf)%21==0
    negatives={buf[i:i+20]:buf[i+20] for i in range(0,len(buf),21)}
    groups=Counter();bad=Counter();marks=bmarks=0
    eligible=cache/f'{side}-eligible.bin'
    with (cache/f'{side}.bin').open('rb') as rows,eligible.open('wb') as out:
        while chunk:=rows.read(22*65536):
            assert len(chunk)%22==0
            result=bytearray()
            for i in range(0,len(chunk),22):
                group=chunk[i+21];mark=chunk[i+20];tag=chunk[i:i+20]
                if tag in negatives:
                    assert negatives.pop(tag)==mark;bad[group]+=1;bmarks+=mark
                else:groups[group]+=1;marks+=mark;result+=chunk[i:i+22]
            out.write(result)
    if negatives:raise ValueError(f'{len(negatives)} unmatched obstruction keys')
    return dict(eligibleGroups={str(g):n for g,n in groups.items()},eligible=sum(groups.values()),
                eligibleMarks=marks,eligibleMass=str(sum(Fraction(n,g) for g,n in groups.items())),
                excluded=sum(bad.values()),excludedMarks=bmarks,eligibleSha256=digest(eligible))

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalogue','seeds','cache'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--mono',action='store_true')
    args=p.parse_args();cat=args.catalogue.resolve();cache=args.cache.resolve();cache.mkdir(exist_ok=True,parents=True)
    if digest(args.seeds)!='c24ff616ac056de300997088e6bccb5808aa97950876163c572c29a1279c28c2':
        raise ValueError('Three-triple obstruction input hash mismatch')
    def compile(name,*sources):
        subprocess.run([args.csc,'-nologo','-optimize+','-r:System.Numerics.dll','-out:'+str(cache/(name+'.exe')),
                        *(HERE/s for s in sources)],check=True)
    def run(name,*params):
        subprocess.run((['mono'] if args.mono else [])+[cache/(name+'.exe'),*map(str,params)],check=True)
    compile('PathCounts','CountCore.cs','PathCounts.cs')
    compile('PathSolver','Phase.cs','PathSolver.cs','StreamShared.cs')
    compile('Check','CheckCoordinates.cs')
    subprocess.run(['node',HERE/'project_seeds.cjs',cat,args.seeds,cache],check=True)
    ref=json.loads((HERE/'classification-input.json').read_text())
    for side in ('negative','positive'):
        counts=cache/f'{side}-counts.txt'
        run('PathCounts',cat,side,cache/f'{side}.bin',counts)
        subprocess.run(['node',HERE/'weighted-check.cjs',cat,side,HERE/'extensions.cjs',counts],check=True)
        if filter_data(cache,side)!=ref[side]:raise ValueError(f'{side} abstract census mismatch')
    current=cache/'positive-eligible.bin';parent=cat/'positive-parents.txt'
    report=[]
    for i,(attempts,seed) in enumerate(json.loads((HERE/'passes.json').read_text()),1):
        wit=cache/f'pass{i}.wit';pending=cache/f'pass{i}.remaining'
        run('PathSolver',parent,current,wit,pending,attempts,2147483647,seed)
        run('Check',parent,current,wit,pending)
        report.append(dict(verified=(current.stat().st_size-pending.stat().st_size)//22,
                           pending=pending.stat().st_size//22,witnessSha256=digest(wit)))
        current=pending
    if current.stat().st_size:raise ValueError('Rational coordinates remain to be verified')
    (cache/'coordinate-receipt.json').write_text(json.dumps(report,indent=2))
