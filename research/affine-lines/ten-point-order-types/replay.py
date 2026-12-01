"""Reproduce the ten-point abstract planar order-type count."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from total import total

HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--identity-cache',type=Path,help='Reuse a completed order-type-identity replay')
    for k in ('eight','positive','negative'):p.add_argument('--'+k,type=Path)
    p.add_argument('--csc',default='csc');p.add_argument('--mono',action='store_true')
    a=p.parse_args()
    root=HERE.parent
    identity=root/'order-type-identity'
    cache=a.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    def run(*cmd):subprocess.run(list(map(str,cmd)),check=True)
    if a.identity_cache:
        cat=a.identity_cache.resolve()
    else:
        if not all((a.eight,a.positive,a.negative)):p.error('Supply the three original catalogues or --identity-cache')
        cat=cache/'identity'
        run(sys.executable,identity/'replay.py','--eight',a.eight.resolve(),'--positive',a.positive.resolve(),
            '--negative',a.negative.resolve(),'--cache',cat,'--csc',a.csc,*(['--mono'] if a.mono else []))
    control=json.loads((identity/'identity.json').read_text())
    gold=json.loads((cat/'identity-result.json').read_text())
    for n in ('9','10'):
        for field in ('connectedMass','connectedIdentity'):
            if gold[n][field]!=control[n][field]:raise ValueError('Identity mass mismatch')
    pins=json.loads((identity/'streams.json').read_text())
    for filename in ('fixed-pos.txt','fixed-neg.txt'):
        if sha256((cat/filename).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=pins[filename]:
            raise ValueError('Fixed-label candidates differ from reference')
    five=cache/'five';five.mkdir(exist_ok=True)
    for name in ('canonical.cjs','order-check.cjs','census.cjs','groups.cjs','exchange.py'):
        copyfile(root/'order-five'/name,five/name)
    for name in ('order-check.cjs','census.cjs','groups.cjs'):run('node',five/name)
    run(sys.executable,five/'exchange.py')
    if (five/'groups.jsonl').read_bytes()!=(root/'order-five/groups.jsonl').read_bytes().replace(b'\r\n',b'\n'):
        raise ValueError('Order-five signed types differ')
    compile_flags=[a.csc,'-nologo','-optimize+']
    native=['mono'] if a.mono else []
    inv=cache/'Invol.exe';audit=cache/'Independent.exe'
    run(*compile_flags,'-out:'+str(inv),root/'maximum-flat/CountCore.cs',HERE/'Enumerate.cs')
    run(*compile_flags,'-out:'+str(audit),HERE/'Independent.cs')
    run(*native,inv,cat,cache/'involutions.txt')
    merged=cache/'symmetric.jsonl'
    run('node',HERE/'merge.cjs',merged,five/'groups.jsonl',cache/'involutions.txt',cat/'fixed-pos.txt',cat/'fixed-neg.txt')
    text=cache/'audit.txt'
    answer=total(merged,identity/'identity.json',text)
    if json.loads(json.dumps(answer))!=json.loads((HERE/'reference.json').read_text()):
        raise ValueError('The symmetric class census or face sum disagrees')
    run(*native,audit,text)
    uniform=[r for r in map(json.loads,merged.read_text().splitlines()) if '0' not in r['word']]
    if 46*312356-sum(r['F']-r['orbits'] for r in uniform)!=14320182:
        raise ValueError('Uniform ten-point control failed')
    (cache/'result.json').write_text(json.dumps(answer,indent=2)+'\n')
    print(answer['order_types'],'abstract planar order types on ten points')

if __name__=='__main__':main()
