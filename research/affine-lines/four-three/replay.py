"""Classify simple ten-element projective types with just a four-point line and a three-point line."""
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

    for script in ('seeds.cjs','enumerate.cjs'):
        subprocess.run(['node',HERE/script,cache],check=True)
    exe=cache/'Solve.exe'
    subprocess.run([a.csc,'-optimize+','-r:System.Numerics.dll','-out:'+str(exe),HERE/'Phase.cs',HERE/'Native.cs'],check=True)
    for name in ('disjoint','intersecting'):
        def read(p):
            data=p.read_bytes()
            assert len(data)%18==0
            return [data[j:j+18] for j in range(0,len(data),18)]
        source=cache/(name+'.bin');exclusions=cache/(name+'-seed.bin')
        assert sha(source)==ref[name]['abstractSHA'] and sha(exclusions)==ref[name]['seedSHA']
        if a.independent_groups:subprocess.run(['node',HERE/'independent.cjs',source],check=True)
        rows=read(source);bad=set(read(exclusions));assert len(rows)==len(set(rows)) and bad<=set(rows)
        cur=cache/(name+'-eligible.bin');cur.write_bytes(b''.join(r for r in rows if r not in bad))
        passes=[]
        for rounds in (3,80,1500,10000):
            folder=cache/(name+'-r'+str(rounds))
            subprocess.run(([a.runner] if a.runner else [])+[exe,cur,folder,str(rounds)],check=True)
            passes.append(audit_witnesses(cur,folder));cur=folder/'hard.bin'
            if not cur.stat().st_size:break
        assert passes==ref[name]['passes'] and not cur.stat().st_size
        print(name,passes)
if __name__=='__main__':main()
