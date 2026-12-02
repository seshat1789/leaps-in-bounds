"""Run the cubic field and Q(sqrt(5)) sign checks using the accompanying small input."""
import argparse,gzip,hashlib,json,subprocess,sys
from pathlib import Path
from perles import parent,word
HERE=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path);parser.add_argument('--all-frames',action='store_true')
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    data=json.loads(gzip.decompress((HERE/'data.json.gz').read_bytes()))
    (out/'data.json').write_text(json.dumps(data))
    (out/'targets.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in data['targets']))
    roots=[];seen=set();old=set()
    for r in data['perles']:
        wr=word(parent(r)+[r['point']])
        assert wr[84:]==r['suffix'] and r['suffix'] not in seen
        seen.add(r['suffix']);old.add(wr[:84]);roots.append(dict(word=wr,key=r['key']))
    assert len(roots)==206 and len(old)==1
    (out/'perles.json').write_text(json.dumps(roots))
    command=[sys.executable,'-B',HERE/'audit.py',out/'targets.jsonl',out]
    if args.all_frames:command.append('--all-frames')
    subprocess.run(command,check=True)
    subprocess.run([sys.executable,'-B',HERE/'fields.py',out/'cubic.json',out/'fields.json'],check=True)
    subprocess.run(['node',HERE/'signed.cjs',out/'data.json',out/'cubic.json',out/'perles.json',out/'reference.json'],check=True)
    for name in ('reference.json','fields.json','cubic.json'):
        assert read(out/name)==read(HERE/name),name
    if args.all_frames:
        assert read(out/'charts.json')==read(HERE/'charts.json')
        assert (out/'charts.sha256').read_text()==(HERE/'charts.sha256').read_text()
    print('All cubic witness, lower-degree exclusion and Perles checks passed.')
if __name__=='__main__':main()
