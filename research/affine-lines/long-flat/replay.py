"""Replay the classification with three FMM archives, standard Python and Node.js."""
import argparse,gzip,json,subprocess
from pathlib import Path
from sources import acquire,prepare
from verify_field import verify as witness
from verify_obstructions import verify as obstruction
HERE=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--classes',type=Path,help='write the exact sorted and hashed projective class stream')
    for k in ('positive','negative','matrices'):parser.add_argument('--'+k,type=Path)
    args=parser.parse_args()
    cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    files=[acquire(k,getattr(args,k),cache) for k in ('positive','negative','matrices')]
    print('Preparing signed parents and verifying input matrices.',flush=True)
    prepare(*files,cache)
    with gzip.open(HERE/'certificates.jsonl.gz','rt',encoding='ascii') as f,(cache/'supplement.jsonl').open('w',encoding='ascii') as out:
        for line in f:
            r=json.loads(line)
            if r['field']=='nonreal':obstruction(r)
            else:
                assert r['field']==('quadratic' if 'perles' in r else 'rational')
                assert all(isinstance(coord,int) if r['field']=='rational' else
                           isinstance(coord,list) and len(coord)==2 and all(type(z) is int for z in coord)
                           for point in r['points'] for coord in point)
                witness(r)
            print(json.dumps({k:r[k] for k in ('key','word','field','max')}),file=out)
    print('Enumerating abstract extensions and checking rational placements.',flush=True)
    result=cache/'census.json'
    command=['node','--max-old-space-size=4096',str(HERE/'census.cjs'),str(cache/'parents.txt'),str(cache/'supplement.jsonl'),str(result)]
    if args.classes:command.append(str(args.classes))
    subprocess.run(command,check=True)
    got=json.loads(result.read_text())
    assert got==json.loads((HERE/'reference.json').read_text())
    print(json.dumps(got,indent=2))
if __name__=='__main__':main()
