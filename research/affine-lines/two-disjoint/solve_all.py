"""Replay native LP reconstruction, verify every integer witness, and retain block receipts."""
from pathlib import Path
import argparse,hashlib,json,subprocess
from check_native import verify

root=Path(__file__).parent.resolve()
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('input',type=Path);p.add_argument('output',type=Path)
p.add_argument('--block-size',type=int,default=32768)
p.add_argument('--mono',action='store_true',help='Run the compiled .NET Framework executable with Mono')
p.add_argument('--engine',type=Path,default=root/'Disjoint.exe')
args=p.parse_args()
source=args.input.resolve();dest=args.output.resolve();dest.mkdir(exist_ok=True,parents=True)
assert source.stat().st_size%17==0
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

results=[]
with source.open('rb') as rows:
    while buf:=rows.read(17*args.block_size):
        i=len(results);folder=dest/f'{i:04}';folder.mkdir(exist_ok=True)
        inputsha=hashlib.sha256(buf).hexdigest();receipt=folder/'checked.json'
        if receipt.exists():
            saved=json.loads(receipt.read_text())
            assert saved['input']==inputsha
            results.append(saved);continue
        current=folder/'input.bin';current.write_bytes(buf)
        checked=[]
        for attempts in (3,80,1500,16000):
            if not current.stat().st_size:break
            target=folder/f'r{attempts}';target.mkdir(exist_ok=True)
            command=(['mono'] if args.mono else [])+[str(args.engine.resolve()),str(current),str(target),str(attempts)]
            run=subprocess.run(command,check=True,capture_output=True,text=True)
            evidence=verify(current,target)
            evidence.update(rounds=attempts,coords=sha(target/'coords.bin'),hard=sha(target/'hard.bin'))
            checked.append(evidence);current=target/'hard.bin'
        r=dict(input=inputsha,count=len(buf)//17,exact=sum(s['exact'] for s in checked),
               marks=sum(s['markings'] for s in checked),hard=current.stat().st_size//17,
               hardFile=current.relative_to(folder).as_posix(),passes=checked)
        assert r['exact']+r['hard']==r['count']
        receipt.write_text(json.dumps(r,indent=2));results.append(r)
        if i%10==0 or r['hard']:print(i,r['count'],r['exact'],r['hard'],flush=True)
with (dest/'hard.bin').open('wb') as out:
    for i,r in enumerate(results):out.write((dest/f'{i:04}'/r['hardFile']).read_bytes())
r=dict(sourceSha256=sha(source),input=sum(v['count'] for v in results),exact=sum(v['exact'] for v in results),
       marks=sum(v['marks'] for v in results),hard=sum(v['hard'] for v in results),blocks=len(results))
(dest/'receipt.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
