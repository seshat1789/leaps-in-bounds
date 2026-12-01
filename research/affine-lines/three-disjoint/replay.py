"""Classify configurations of ten projective points with three disjoint collinear triples."""
import argparse,hashlib,itertools,json,os,subprocess
from pathlib import Path
from catalog import acquire,dual
from verify_obstructions import verify as seed_verify,terms
from audit import verify as integer_audit
import gzip
HERE=Path(__file__).resolve().parent
T=[(a,b,c) for c in range(10) for b in range(c) for a in range(b)]
def file_sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare_parents(files,cache):
    for name,file in files.items():
        rows=acquire(name,file,cache)
        selected=[]
        for i,s in enumerate(rows):
            if s.count(b'0')!=3:continue
            if name=='negative':s=dual(s)
            if len({v for t,c in zip(T,s) if c==48 for v in t})==9:selected.append(str(i).encode()+b' '+s)
        assert len(selected)==(540 if name=='positive' else 3)
        (cache/(name+'-parents.txt')).write_bytes(b'\n'.join(selected)+b'\n')

def prepare_seeds(file,cache):
    assert file_sha(file)=='f930ab72772e853ccb2eb0231382dbcce3b8b7cffe718203fc7784833259ccfb'
    with gzip.open(file,'rt') as f:seeds=list(map(json.loads,f))
    assert len(seeds)==242
    out=[]
    for r in seeds:
        seed_verify(r);word=r['word']
        signed={p:('-0+'.index(c)-1) for p,c in zip(T,word)}
        def d(a,b,c):
            t=(a,b,c);return signed[tuple(sorted(t))]*(-1)**sum(x>y for x,y in itertools.combinations(t,2))
        elig=[]
        for j,t in enumerate(T):
            others=sorted(set(range(10))-set(t))
            if all(d(p,a,c)*d(p,b,e)==d(p,a,e)*d(p,b,c) for p in t for a,b in [tuple(i for i in t if i!=p)] for c,e in itertools.combinations(others,2)):
                elig.append(j)
        protected=set();strict=[]
        for p,a,b,c,e,hi,lo,flag,_ in r['proof']:
            tr=terms(word,p,a,b,c,e);protected.update(tr[hi][0]);protected.update(tr[lo][0])
            if flag:strict.append(set(tr[3-hi-lo][0]))
        for triple in itertools.combinations(elig,3):
            if len({v for i in triple for v in T[i]})!=9:continue
            z=set(triple)
            assert not (z&protected) and any(not(q&z) for q in strict)
            out.append(''.join('0' if j in z else s for j,s in enumerate(word)))
    assert len(out)==837
    (cache/'bad-words.txt').write_bytes(('\n'.join(out)+'\n').encode())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--seeds',type=Path,required=True)
    for k in ('positive','negative'):parser.add_argument('--'+k,type=Path)
    parser.add_argument('--csc',default='csc');parser.add_argument('--runner',help='e.g. mono on Linux')
    args=parser.parse_args();cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    prepare_parents({k:getattr(args,k) for k in ('positive','negative')},cache)
    prepare_seeds(args.seeds,cache)
    subprocess.run(['node',HERE/'enumerate.cjs',cache],check=True)
    reference=json.loads((HERE/'reference.json').read_text())
    assert json.loads((cache/'abstract.json').read_text())==reference['abstract']
    eligible=cache/'positive-eligible.bin';assert file_sha(eligible)==reference['eligibleSHA256']
    assert (cache/'negative-eligible.bin').stat().st_size==0
    exe=cache/'Three.exe'
    subprocess.run([args.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(exe),HERE/'Native.cs',HERE/'Phase.cs'],check=True)
    current=eligible;count=marks=0;receipts=[]
    for rounds in (3,80,1500,16000):
        if not current.stat().st_size:break
        folder=cache/('r'+str(rounds))
        subprocess.run(([args.runner] if args.runner else [])+[exe,current,folder,str(rounds)],check=True)
        proof=integer_audit(current,folder);count+=proof['exact'];marks+=proof['markings']
        receipts.append(dict(rounds=rounds,**proof,coordinateSHA256=file_sha(folder/'coords.bin')))
        current=folder/'hard.bin'
    assert not current.stat().st_size and (count,marks)==(224692,2244985)
    result=dict(rational=count,rationalMarkings=marks,nonreal=580,nonrealMarkings=5724,passes=receipts)
    (cache/'geometry.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
