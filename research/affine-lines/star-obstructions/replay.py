"""Regenerate the three- and four-triple star obstruction streams from original FMM archives and signed seed proofs."""
import argparse,gzip,hashlib,json,subprocess
from pathlib import Path
import catalog
import verify_obstructions as verifier
HERE=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--seeds',type=Path,required=True,help='seed-proofs.jsonl.gz from the one-triple package')
    for k in ('positive','negative'):parser.add_argument('--'+k,type=Path)
    args=parser.parse_args();cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    pos=catalog.acquire('positive',args.positive,cache);neg=catalog.acquire('negative',args.negative,cache)
    ids=[i for i,w in enumerate(pos) if b'0' not in w]
    assert ids==list(range(4381)) and [i for i,w in enumerate(neg) if b'0' not in w]==[0]
    parent=cache/'parents.txt';parent.write_bytes(b'\n'.join([*pos[:4381],catalog.dual(neg[0])])+b'\n')
    path=args.seeds
    reference=json.loads((HERE/'reference.json').read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==reference['seedProofArchiveSHA256']
    seeds=[];checks=[]
    with gzip.open(path,'rt',encoding='ascii') as f:
        for record in map(json.loads,f):
            verifier.verify(record);word=record['word'];seeds.append(word)
            required=set();strict=[]
            for p,a,b,c,d,hi,lo,is_strict,weight in record['proof']:
                terms=verifier.terms(word,p,a,b,c,d)
                required.update(terms[hi][0]);required.update(terms[lo][0])
                if is_strict:strict.append(terms[3-hi-lo][0])
            checks.append(dict(required=sorted(required),strict=strict))
    assert len(seeds)==len(set(seeds))==242
    seedfile=cache/'seeds.txt';seedfile.write_bytes(('\n'.join(seeds)+'\n').encode())
    rules=cache/'strict.json';rules.write_text(json.dumps(checks))
    subprocess.run(['node',HERE/'star_obstructions.cjs',parent,seedfile,cache,rules],check=True)
    actual=json.loads((cache/'reference.json').read_text());assert actual==reference['classification']
    for name,pin in reference['outputSHA256'].items():assert hashlib.sha256((cache/name).read_bytes()).hexdigest()==pin
    print(json.dumps(reference,indent=2))
if __name__=='__main__':main()

