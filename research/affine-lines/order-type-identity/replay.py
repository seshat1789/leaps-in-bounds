"""Reproduce the chamber identity and fixed-label candidate streams from rank-three parent catalogues."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
import html,json,re,subprocess

HERE=Path(__file__).parent.resolve()
ARCHIVES={'positive':'297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139',
          'negative':'a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7'}
CATALOGUES={'eight':'b9a6bc751bb94d6db41b89b23b16c4b2ccdb00ccc689541152179d11a8a0a929',
            'positive':'57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd',
            'negative':'5a09b12d4634abaf9fe50cbbf530e6d9fb444021dc8beb41a51e201bfa87ba5b'}
def prepare(side,path,cache):
    if side=='eight':
        page=html.unescape(path.read_text(encoding='utf-8'))
        rows=re.findall(r'IC\(8,3,\s*(\d+)\)\s*=\s*([+0-]{56})(?=\s*<)',page)
        if [int(i) for i,_ in rows]!=list(range(1,4891)):raise ValueError('Incomplete eight-element HTML catalogue')
        words=[s.encode('ascii') for _,s in rows]
    else:
        if sha256(path.read_bytes()).hexdigest()!=ARCHIVES[side]:raise ValueError('Input zip hash mismatch')
        with ZipFile(path) as a:
            member,=a.namelist();words=a.read(member).splitlines()
        if side=='negative':
            triples=sorted(combinations(range(9),3),key=lambda t:t[::-1]);flip=bytes.maketrans(b'+-',b'-+')
            words=[bytes(flip[v] if (sum(t)-3)%2 else v for t,v in zip(triples,reversed(row))) for row in words]
    data=b'\n'.join(words)+b'\n'
    if sha256(data).hexdigest()!=CATALOGUES[side]:raise ValueError('Normalized parent signs hash mismatch')
    dst=cache/(side+'-parents.txt');dst.write_bytes(data);return dst

def compute(n,labels,cache):
    bins=Counter();faces=Counter()
    for label in labels:
        groups={}
        for line in (cache/(label+'-actions.txt')).open():
            idx,_,actions=line.split();groups[int(idx)]=len(actions.split(','))
        for line in (cache/(label+'.txt')).open():
            ix,raw,old,delta=map(int,line.split());g=groups.get(ix,1)
            bins[g]+=raw;faces[g]+=raw*old+delta
    weightedMass=sum(Q(k,g) for g,k in bins.items());weightedFaces=sum(Q(k,g) for g,k in faces.items())
    return (weightedMass-Q(1,4))/n,(weightedFaces-Q(n-1,2))/n

def main():
    p=ArgumentParser(description=__doc__)
    for k in ('eight','positive','negative','cache'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--mono',action='store_true')
    args=p.parse_args();cache=args.cache.resolve();cache.mkdir(exist_ok=True,parents=True)
    for name in ('Chambers','Fixed'):subprocess.run([args.csc,'-nologo','-optimize+','-out:'+str(cache/(name+'.exe')),HERE/(name+'.cs')],check=True)
    def run(name,*params):subprocess.run((['mono'] if args.mono else [])+[cache/(name+'.exe'),*map(str,params)],check=True)
    for label in CATALOGUES:
        n=8 if label=='eight' else 9
        words=prepare(label,getattr(args,label),cache);actions=cache/(label+'-actions.txt')
        subprocess.run(['node',HERE/'actions.cjs',str(n),words,actions],check=True)
        run('Chambers',n,words,cache/(label+'.txt'),0,1000000)
        if n==9:run('Fixed',words,actions,cache/('fixed-'+label[:3]+'.txt'))
    for n in (8,9):
        outfile=cache/f'direct{n}.json'
        subprocess.run(['node',HERE/'topes.cjs',cache,str(n),outfile],check=True)
        if json.loads(outfile.read_text())!=json.loads((HERE/outfile.name).read_text()):raise ValueError('Direct Burnside control failed')
    for filename,digest in json.loads((HERE/'streams.json').read_text()).items():
        if sha256((cache/filename).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=digest:raise ValueError('Candidate/count stream hash mismatch for '+filename)
    reference=json.loads((HERE/'identity.json').read_text())
    result={}
    for n,labels in ((9,['eight']),(10,['positive','negative'])):
        mass,identity=compute(n,labels,cache);ref=reference[str(n)]
        if (str(mass),str(identity))!=(ref['connectedMass'],ref['connectedIdentity']):raise ValueError('Identity total mismatch')
        result[n]=dict(connectedMass=str(mass),connectedIdentity=str(identity))
    (cache/'identity-result.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
