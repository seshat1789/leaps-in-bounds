"""Reproduce the 14 four-triple signed class streams with bounded memory."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
import hashlib,json,subprocess,sys
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).parent.resolve()
SHA={'positive':'297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139',
     'negative':'a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7'}
TRIPLES=sorted(combinations(range(9),3),key=lambda t:t[::-1])

def parents(path,side):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA[side]:raise ValueError('Nine-element archive checksum mismatch')
    with ZipFile(path) as a:
        member,=a.namelist();words=a.read(member).decode('ascii').splitlines()
    if len(set(words))!=len(words) or len(words)!=(460779 if side=='positive' else 274):raise ValueError('Incomplete nine-point archive')
    words=[w for w in words if w.count('0')<=2]
    if side=='negative':
        neg={'+':'-','-':'+','0':'0'}
        words=[''.join(neg[s] if (sum(t)-3)%2 else s for t,s in zip(TRIPLES,reversed(w))) for w in words]
    if len(words)!=(106914 if side=='positive' else 19):raise ValueError('Wrong number of eligible parents')
    return words

def records(path):
    with path.open('rb') as f:
        while chunk:=f.read(17*65536):
            if len(chunk)%17:raise ValueError(f'Truncated stream {path}')
            for i in range(0,len(chunk),17):yield chunk[i:i+17]

def summary(hist,marks):
    return dict(classes=sum(hist.values()),marks=marks,groups={str(i):n for i,n in hist.items()},
                mass=str(sum(Fraction(n,i) for i,n in hist.items())))

def merge(cache,sid,chunks,orbit):
    # Each shape is sorted independently; the largest has fewer than 4.5 million records.
    combined=[row for folder in chunks for row in records(folder/(sid+'.bin'))]
    combined.sort()
    seeds=set(records(cache/'seeds'/(sid+'.bin')));seedCount=len(seeds)
    allGroups=Counter();badGroups=Counter();marks=bmarks=0
    weighted=Counter()
    for folder in chunks:
        for line in (folder/'counts.txt').read_text().splitlines():
            fields=line.split()
            if fields[0]==sid:
                if len(fields)==6:
                    for pair in fields[5].split(','):
                        g,n=map(int,pair.split(':'));weighted[g]+=n
                assert (folder/(sid+'.bin')).stat().st_size==17*int(fields[3])
    sha=hashlib.sha256();previous=None
    with (cache/'catalogue'/(sid+'.bin')).open('wb') as out,(cache/'eligible'/(sid+'.bin')).open('wb') as good:
        for row in combined:
            if previous is not None and row[:15]==previous[:15]:raise ValueError('Duplicate signed class')
            previous=row;sha.update(row);out.write(row);m,g=row[15:];marks+=m;allGroups[g]+=1
            if row in seeds:
                seeds.remove(row);bmarks+=m;badGroups[g]+=1
            else:good.write(row)
    if seeds or sum(badGroups.values())!=seedCount:raise ValueError('Missing signed seed obstruction')
    a,b=summary(allGroups,marks),summary(badGroups,bmarks)
    rawMass=sum(Fraction(n,g) for g,n in weighted.items())
    if rawMass!=len(orbit)*Fraction(a['mass']):raise ValueError('Weighted rooted mass identity failed')
    return dict(abstract=a,nonreal=b,eligible=dict(classes=a['classes']-b['classes'],marks=marks-bmarks,
                mass=str(Fraction(a['mass'])-Fraction(b['mass']))),raw=sum(weighted.values()),
                selectedOrbit=list(map(int,orbit)),rootedRawGroups={str(i):n for i,n in weighted.items()},
                streamSha256=sha.hexdigest())

def main():
    p=ArgumentParser(description=__doc__)
    for k in ('positive','negative','projections','cache'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--mono',action='store_true')
    args=p.parse_args();cache=args.cache.resolve();cache.mkdir(exist_ok=True,parents=True)
    def run(name,*params):subprocess.run((['mono'] if args.mono else [])+[cache/(name+'.exe'),*map(str,params)],check=True)
    def compile(name,*sources):subprocess.run([args.csc,'-nologo','-optimize+','-out:'+str(cache/(name+'.exe')),*(HERE/s for s in sources)],check=True)
    subprocess.run([sys.executable,'-B',HERE/'templates.py',cache/'templates.txt'],check=True)
    compile('Counts','Canonical.cs','CountCore.cs','Counts.cs');compile('Words','Canonical.cs','Words.cs')
    templates={l.split()[0]:l.split()[1] for l in (cache/'templates.txt').read_text().splitlines()}
    with (cache/'seed-words.txt').open('w',encoding='ascii') as out:
        for sid in templates:
            with (args.projections/(sid+'.jsonl')).open() as f:
                for row in map(json.loads,f):
                    if not row['direct']:raise ValueError('Uncertified obstruction')
                    print(sid,row['marks'],row['word'],file=out)
    run('Words',cache/'templates.txt',cache/'seed-words.txt',cache/'seeds')
    chunks=[]
    for side in ('negative','positive'):
        selected=parents(getattr(args,side),side);path=cache/(side+'-parents.txt')
        path.write_bytes(('\n'.join(selected)+'\n').encode())
        subprocess.run(['node',HERE/'actions.cjs','9',path,cache/(side+'-actions.txt')],check=True)
        for lo in range(0,len(selected),8192):
            out=cache/(side+f'-{lo:06}');run('Counts',cache,side,out,cache/'templates.txt','all','1',lo,lo+8192);chunks.append(out)
    for d in ('catalogue','eligible'):(cache/d).mkdir(exist_ok=True)
    reference=json.loads((HERE/'complete.json').read_text());result={}
    for sid,orbit in templates.items():
        result[sid]=merge(cache,sid,chunks,orbit)
        if result[sid]!=reference[sid]:raise ValueError(f'Complete census failed reference check on {sid}')
    (cache/'complete.json').write_text(json.dumps(result,indent=2))
    print('Exact four-triple reference matched all 14 shapes.')

if __name__=='__main__':main()
