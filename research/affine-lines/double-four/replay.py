"""Reproduce the two-four-point-flat census from the original sign archives and certified uniform seeds."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
import gzip,hashlib,json,subprocess
from parents_four import select
from partition import partition
from receipt import receipt
from verify_obstructions import terms,verify

HERE=Path(__file__).resolve().parent
SHA={
    'positive':'297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139',
    'negative':'a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7',
    'seeds':'f930ab72772e853ccb2eb0231382dbcce3b8b7cffe718203fc7784833259ccfb'}
TRIPLES=sorted(combinations(range(9),3),key=lambda t:t[::-1])
def dual(row):
    transformed=[]
    for triple,entry in zip(TRIPLES,reversed(row),strict=True):
        if (sum(triple)-3)%2:entry={'+':'-','-':'+','0':'0'}[entry]
        transformed.append(entry)
    return ''.join(transformed)
def source(path,side):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA[side]:raise ValueError(f'Unexpected {side} archive')
    with ZipFile(path) as archive:
        member,=archive.namelist();rows=archive.read(member).decode('ascii').splitlines()
    if len(set(rows))!=len(rows) or len(rows)!=(460779 if side=='positive' else 274):raise ValueError('Nine-point catalog is incomplete')
    return rows if side=='positive' else [dual(r) for r in rows]
def certified_seeds(path,cache):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA['seeds']:raise ValueError('Uniform seed certificate checksum mismatch')
    with gzip.open(path,'rt',encoding='ascii') as f:seeds=list(map(json.loads,f))
    if len(seeds)!=len({s['word'] for s in seeds}) or len(seeds)!=242:raise ValueError('Incomplete seeds')
    rules=[]
    for s in seeds:
        verify(s);required=set();strict=[]
        for p,a,b,c,d,hi,lo,flag,_ in s['proof']:
            relation=terms(s['word'],p,a,b,c,d)
            required.update(relation[hi][0]);required.update(relation[lo][0])
            if flag:strict.append(relation[3-hi-lo][0])
        rules.append(dict(required=sorted(required),strict=strict))
    (cache/'seed-words.txt').write_text('\n'.join(s['word'] for s in seeds)+'\n')
    (cache/'rules.json').write_text(json.dumps(rules))
    return seeds
def verify_projections(seeds,path):
    rows=json.loads(path.read_text());total=0
    for case in rows:
        source=seeds[case['id']];letters=list(source['word'])
        if len(set(case['zeros']))!=8:raise ValueError('Wrong number of zero brackets')
        for z in case['zeros']:letters[z]='0'
        word=''.join(letters);proof=[]
        for p,a,b,c,d,hi,lo,_,weight in source['proof']:
            relation=terms(word,p,a,b,c,d);flag=int(bool(relation[3-hi-lo][1]))
            proof.append([p,a,b,c,d,hi,lo,flag,weight])
        verify(dict(word=word,proof=proof));total+=1
    if total!=13:raise ValueError('Unexpected obstruction count')
    return total

def main():
    p=ArgumentParser(description=__doc__)
    for k in ('positive','negative','seeds','cache'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--mono',action='store_true')
    args=p.parse_args();cache=args.cache.resolve();cache.mkdir(exist_ok=True,parents=True)
    def node(script,*arguments):subprocess.run(['node',HERE/script,*map(str,arguments)],check=True)
    def compile(exe,*sources):subprocess.run([args.csc,'-nologo','-optimize+','-r:System.Numerics.dll','-out:'+str(cache/(exe+'.exe')),*(HERE/s for s in sources)],check=True)
    def run(exe,*arguments):subprocess.run((['mono'] if args.mono else [])+[cache/(exe+'.exe'),*map(str,arguments)],check=True)
    for side in ('positive','negative'):select(source(getattr(args,side),side),cache/(side+'.txt'))
    if (cache/'negative.txt').read_bytes():raise ValueError('Unexpected negative parents with two distinct four-point flats')
    selected=[line.split() for line in (cache/'positive.txt').read_text().splitlines()]
    if len(selected)!=330:raise ValueError('Unexpected positive parent population')
    (cache/'compact.txt').write_text('\n'.join(s[3] for s in selected)+'\n')
    node('actions.cjs',9,cache/'compact.txt',cache/'compact-actions.txt')
    actions=[]
    for line in (cache/'compact-actions.txt').read_text().splitlines():
        i,rest=line.split(' ',1);actions.append(selected[int(i)][0]+' '+rest)
    (cache/'actions.txt').write_text('\n'.join(actions)+'\n')
    node('census.cjs',HERE/'extensions.cjs',HERE/'canonical.cjs',cache/'positive.txt',cache/'abstract.bin',cache/'parent-counts.txt')
    node('pencil-groups.cjs',HERE/'canonical.cjs',cache/'abstract.bin',cache/'groups.bin')
    compile('Independent','IndependentCounts.cs')
    (cache/'independent-parents.txt').write_text('\n'.join(row[0]+' '+row[3] for row in selected)+'\n')
    run('Independent',cache/'independent-parents.txt',cache/'independent-counts.txt')
    independent=[line.split() for line in (cache/'independent-counts.txt').read_text().splitlines()]
    primary=[line.split() for line in (cache/'parent-counts.txt').read_text().splitlines()]
    if independent!=[[idx,count] for idx,_,count in primary]:raise ValueError('Independent per-parent counts disagree')
    seeds=certified_seeds(args.seeds,cache)
    node('projections.cjs',HERE/'canonical.cjs',cache/'seed-words.txt',cache/'rules.json',cache/'projected.json')
    verify_projections(seeds,cache/'projected.json')
    current=cache/'eligible.bin'
    partition(cache/'abstract.bin',cache/'projected.json',current)
    compile('DoubleFour','Phase.cs','DoubleFour.cs','Coordinates.cs')
    for name,attempts,salt in [('first',3,13579),('second',200,60013),('third',10000,91909)]:
        pending=cache/(name+'.pending');run('DoubleFour',current,cache/(name+'.txt'),pending,attempts,salt);current=pending
    result=json.loads(json.dumps(receipt(cache,cache/'actions.txt')))
    (cache/'receipt.json').write_text(json.dumps(result,indent=2))
    reference=json.loads((HERE/'reference.json').read_text())
    # Text-coordinate streams can use different line terminators across hosts.
    # Sign verification, pass counts, and each binary census hash are portable.
    for r in (result,reference):
        for step in r['passes']:step.pop('coordinates_sha256')
    if result!=reference:raise ValueError('Complete census receipt differs')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
