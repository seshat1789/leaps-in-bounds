"""Cold archive to abstract census, forbidden proofs, and independently checked integer witnesses."""
import argparse,hashlib,json,os,subprocess,sys
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent
TR=[(a,b,c) for c in range(9) for b in range(c) for a in range(b)]
def source(path,sha):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:raise ValueError('input SHA mismatch')
    with ZipFile(path) as f:
        name,=f.namelist();return f.read(name).splitlines()
def dual(w):
    flip=bytes.maketrans(b'+-',b'-+')
    return bytes(flip[v] if (sum(t)-3)%2 else v for t,v in zip(TR,reversed(w)))
def chosen(word):
    if word.count(b'0')!=2:return False
    a,b=[set(t) for t,s in zip(TR,word) if s==48];return len(a&b)==1
def replay(args):
    cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy();env['TRIANGLE_CACHE']=str(cache)
    def run(*cmd):subprocess.run(cmd,env=env,check=True)
    yes=source(args.positive,'297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139')
    no=list(map(dual,source(args.negative,'a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7')))
    selected=list(filter(chosen,yes+no));assert len(selected)==54239
    (cache/'parents.txt').write_bytes(b'\n'.join(selected)+b'\n')
    (cache/'all-negative-nine.txt').write_bytes(b'\n'.join(no)+b'\n')
    if hashlib.sha256(args.seeds.read_bytes()).hexdigest()!='f7285e0a360fe2a76d5a5ba3623519d2d103d0a473fcd8b39e514fc509e062b4':raise ValueError('seed SHA')
    run(sys.executable,HERE/'triangles.py',args.seeds,cache/'triangles.json')
    run('node',HERE/'negative.cjs');run('node',HERE/'uniform-negative.cjs')
    if args.prepare_only:return
    run('node',HERE/'enumerate.cjs');run(sys.executable,HERE/'merge.py','chunks','full-set')
    run('node',HERE/'groups.cjs',cache)
    if json.loads((cache/'group-control.json').read_text())!=json.loads((HERE/'group-control.json').read_text()):raise ValueError('independent groups')
    run(args.csc,'-optimize+','-out:'+str(cache/'Control.exe'),HERE/'Control.cs')
    runner=[args.runner] if args.runner else []
    run(*runner,cache/'Control.exe',cache/'parents.txt',cache/'independent-counts.txt')
    obs=list(map(int,(cache/'independent-counts.txt').read_text().splitlines()))
    if len(obs)!=54239 or sum(obs)!=9238118:raise ValueError('independent extension count')
    for path in (cache/'chunks').glob('*.json'):
        chunk=json.loads(path.read_text());assert sum(obs[chunk['i']:chunk['end']])==chunk['raw']
    run(args.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(cache/'Triangle.exe'),HERE/'Triangle.cs',HERE/'Binary.cs')
    exe=([args.runner] if args.runner else [])+[cache/'Triangle.exe']
    for tier in (64,1024,32768):
        run(*exe,'binary',cache/'full-set/eligible.bin',cache/'certificates',str(tier))
        if all(r[1]==r[2] for p in (cache/'certificates').glob('*.done') if (r:=p.read_text().split())):break
    run(sys.executable,HERE/'verify.py',cache/'full-set/eligible.bin',cache/'certificates','--output',cache/'determinants.json')
    report=json.loads((cache/'determinants.json').read_text())
    expected=json.loads((HERE/'reference.json').read_text())['census']['eligible']
    if not report['complete'] or report['unresolved'] or report['rows']!=expected['classes'] or report['marking_orbits']!=expected['markings'] or report['canonical_records_sha256']!=expected['sha256']:raise ValueError('incomplete integer witness set')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('positive','negative','seeds','cache'):p.add_argument('--'+name,required=True,type=Path)
    p.add_argument('--csc',default='csc');p.add_argument('--runner');p.add_argument('--prepare-only',action='store_true')
    replay(p.parse_args())

