"""Classify simple ten-element projective types with exactly one four-point line."""
import argparse,gzip,hashlib,json,subprocess
from fractions import Fraction
from pathlib import Path
from catalog import acquire,dual
from verify_obstructions import verify as seed_verify,terms
from audit import verify as audit_witnesses
HERE=Path(__file__).resolve().parent
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True);parser.add_argument('--seeds',type=Path,required=True)
    for k in ('positive','negative'):parser.add_argument('--'+k,type=Path)
    parser.add_argument('--csc',default='csc');parser.add_argument('--runner',help='e.g. mono on Linux')
    parser.add_argument('--independent-groups',action='store_true')
    a=parser.parse_args();cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    ref=json.loads((HERE/'reference.json').read_text())
    for name in ('positive','negative'):
        rows=acquire(name,getattr(a,name),cache)
        if name=='negative':rows=list(map(dual,rows))
        (cache/(name+'-parents.txt')).write_bytes(b'\n'.join(rows)+b'\n')
    assert sha(a.seeds)=='f930ab72772e853ccb2eb0231382dbcce3b8b7cffe718203fc7784833259ccfb'
    with gzip.open(a.seeds,'rt') as f:original=list(map(json.loads,f))
    assert len(original)==242
    seeds=[];rules=[]
    for r in original:
        seed_verify(r);word=r['word'];seeds.append(word);protected=set();strict=[]
        for p,a1,b,c,d,hi,lo,flag,_ in r['proof']:
            tr=terms(word,p,a1,b,c,d);protected.update(tr[hi][0]);protected.update(tr[lo][0])
            if flag:strict.append(tr[3-hi-lo][0])
        rules.append(dict(required=sorted(protected),strict=strict))
    (cache/'seeds.txt').write_bytes(('\n'.join(seeds)+'\n').encode())
    (cache/'strict.json').write_text(json.dumps(rules))
    for script in ('seeds.cjs','enumerate.cjs'):subprocess.run(['node',HERE/script,cache],check=True)
    assert json.loads((cache/'seed-receipt.json').read_text())==ref['seeds']
    assert json.loads((cache/'abstract.json').read_text())==ref['abstract']
    for name,pin in ref['files'].items():
        if name!='eligible.bin':assert sha(cache/name)==pin
    subprocess.run(['node',HERE/'orders.cjs',cache],check=True)
    by_order=json.loads((cache/'orders.json').read_text())
    mass={k:dict(orders=h,mass=str(sum(Fraction(n,int(g)) for g,n in h.items()))) for k,h in by_order.items()}
    assert mass==json.loads((HERE/'mass-reference.json').read_text())
    if a.independent_groups:subprocess.run(['node',HERE/'independent-groups.cjs',cache/'abstract.bin'],check=True)
    def records(path):
        data=path.read_bytes();assert len(data)%16==0
        return [data[j:j+16] for j in range(0,len(data),16)]
    universe=records(cache/'abstract.bin');bad=set(records(cache/'forbidden.bin'))
    assert len(set(universe))==len(universe) and set(universe)>bad
    current=cache/'eligible.bin';current.write_bytes(b''.join(r for r in universe if r not in bad))
    assert sha(current)==ref['files']['eligible.bin']
    exe=cache/'Four.exe';subprocess.run([a.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(exe),HERE/'Phase.cs',HERE/'Native.cs'],check=True)
    receipts=[];good=marks=0
    for rounds in (3,80,1500,16000):
        if not current.stat().st_size:break
        out=cache/('r'+str(rounds));subprocess.run(([a.runner] if a.runner else [])+[exe,current,out,str(rounds)],check=True)
        proof=audit_witnesses(current,out);good+=proof['exact'];marks+=proof['markings']
        receipts.append(dict(rounds=rounds,**proof,coordinateSHA256=sha(out/'coords.bin')))
        current=out/'hard.bin'
    assert not current.stat().st_size and (good,marks)==(183709,1832014)
    result=dict(rational=good,rationalMarkings=marks,nonreal=len(bad),nonrealMarkings=sum(r[-1] for r in bad),passes=receipts)
    (cache/'geometry.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
