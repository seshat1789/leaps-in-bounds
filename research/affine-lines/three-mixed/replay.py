"""Reproduce the realizability classification of the mixed three-triple shape."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('catalogue-cache','projections','cache'):
        parser.add_argument('--'+key, type=Path, required=True)
    parser.add_argument('--csc', default='csc')
    parser.add_argument('--runner', help='Use mono with mcs on Linux')
    args = parser.parse_args()
    cat,cache = args.catalogue_cache.resolve(),args.cache.resolve()
    cache.mkdir(parents=True,exist_ok=True)
    root = HERE.parent
    centered = root/'centered-triples'
    sys.path.insert(0,str(centered))
    from weights import weights
    from remove_forbidden import filter_records
    def run(*cmd):
        subprocess.run(list(map(str,cmd)),check=True)
    def compile_exe(name,*src):
        run(args.csc,'-nologo','-optimize+','-r:System.Numerics.dll','-out:'+str(cache/(name+'.exe')),*src)
    def native(name,*argv):
        run(*([args.runner] if args.runner else []),cache/(name+'.exe'),*argv)
    compile_exe('Mixed',root/'maximum-flat/CountCore.cs',HERE/'Mixed.cs')
    compile_exe('Fixed',centered/'PrivatePhase.cs',HERE/'MixedSolver.cs',centered/'StreamShared.cs')
    compile_exe('Audit',centered/'CheckCoordinates.cs')
    seed_file = args.projections.resolve()/'mixed.jsonl'
    all_seeds = {json.loads(row)['key'] for row in seed_file.read_text().splitlines()}
    if len(all_seeds)!=4930:
        raise ValueError('Incomplete nonrealizable classification')
    def source_for(label):
        return cat/(label+'-parents.txt')
    def project(label,source,remainder):
        report=cache/(label+'-matched.json')
        run('node',HERE/'filter-seeds.cjs',root/'long-flat/canonical.cjs',
            seed_file,source_for(label),source,cache/(label+'.bad'),remainder,report)
        return set(json.loads(report.read_text())['keys'])
    def sha(path):
        with path.open('rb') as f:
            digest=hashlib.sha256()
            for block in iter(lambda:f.read(1024*1024),b''):
                digest.update(block)
        return digest.hexdigest()
    def solve(source,name,rounds,salt):
        witness,pending=cache/(name+'.witness'),cache/(name+'.remaining')
        native('Fixed',source_for('positive'),source,witness,pending,rounds,2147483647,salt)
        native('Audit',source_for('positive'),source,witness,pending)
        count=(source.stat().st_size-pending.stat().st_size)//22
        return pending,dict(verified=count,witness_sha256=sha(witness))
    for label in ('negative','positive'):
        raw,counts=cache/(label+'.bin'),cache/(label+'-counts.txt')
        native('Mixed',cat,label,raw,counts)
        run('node',HERE/'weighted-check.cjs',cat,label,root/'long-flat/extensions.cjs',
            cache/(label+'-independent.txt'),counts)
    neg=project('negative',cache/'negative.bin',cache/'negative.eligible')
    first,first_receipt=solve(cache/'positive.bin','first',3,13579)
    next_source=cache/'second.input'
    pos=project('positive',first,next_source)
    if neg&pos or neg|pos!=all_seeds or (cache/'negative.eligible').stat().st_size:
        raise ValueError('Obstruction keys do not form the expected partition')
    eligible=cache/'all-eligible.bin'
    filter_records(cache/'positive.bin',cache/'positive.bad',eligible)
    metric=weights(eligible)
    second,second_receipt=solve(next_source,'second',100,60013)
    third,third_receipt=solve(second,'third',12000,91909)
    receipts=[first_receipt,second_receipt,third_receipt]
    if third.stat().st_size or sum(r['verified'] for r in receipts)!=metric['classes']:
        raise ValueError('Incomplete realization coverage')
    if sum(json.loads(row)['marks'] for row in seed_file.read_text().splitlines())!=49268:
        raise ValueError('Wrong number of nonrealizable markings')
    metric['orders']={str(k):v for k,v in metric['orders'].items()}
    result=dict(rational=metric,eligible_sha256=sha(eligible),passes=receipts,
                nonreal_classes=len(all_seeds),nonreal_markings=49268)
    expected=json.loads((HERE/'reference.json').read_text())
    if {k:v for k,v in result.items() if k!='passes'}!={k:v for k,v in expected.items() if k!='passes'}:
        raise ValueError('Unexpected realizability totals or signed class digest')
    (cache/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
