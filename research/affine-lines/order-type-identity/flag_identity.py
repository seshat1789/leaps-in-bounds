"""Verify the chamber identity by charging every point–flat incidence directly."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json,subprocess

HERE=Path(__file__).parent.resolve()
def aggregate(catalogue,cache):
    results={};reference=json.loads((HERE/'identity.json').read_text())
    for n,sides in [(9,['eight']),(10,['positive','negative'])]:
        masses=Counter();slots=Counter();digests={}
        for side in sides:
            orders={int(i):len(words.split(',')) for i,_,words in
                    (row.split() for row in (catalogue/(side+'-actions.txt')).open())}
            f=cache/(side+'-flags.txt')
            digests[side]=sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            with f.open() as flags,(catalogue/(side+'.txt')).open() as prior:
                for i,(l,r) in enumerate(zip(flags,prior,strict=True)):
                    idx,raw,*counts=map(int,l.split());previous=list(map(int,r.split()))
                    if (idx,raw)!=(i,previous[1]) or previous[0]!=i:raise ValueError('Raw multiplicity disagrees')
                    if sum(counts)!=(n-1)*raw or len(counts)!=n-2:raise ValueError('Incomplete point incidences')
                    g=orders.get(i,1);masses[g]+=raw
                    for k,hits in enumerate(counts,2):
                        if hits<0 or hits%(k-1):raise ValueError('Incomplete flat incidence block')
                        slots[g,k]+=hits
        perSize={k:sum(Q(hits,g*k) for (g,j),hits in slots.items() if j==k) for k in range(2,n)}
        weightedFlags=sum(perSize.values())
        connectedMass=(sum(Q(t,g) for g,t in masses.items())-Q(1,4))/n
        near=Q(n-2,4*(n-1))+Q(1,8)
        identity=connectedMass+weightedFlags-near
        assert str(connectedMass)==reference[str(n)]['connectedMass']
        assert str(identity)==reference[str(n)]['connectedIdentity']
        results[str(n)]=dict(weightedFlags=str(weightedFlags),nearContribution=str(near),
            connectedMass=str(connectedMass),connectedIdentity=str(identity),
            weightedContributionsByFlatSize={str(k):str(v) for k,v in perSize.items()},normalizedFlagSha256=digests)
    return results

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalogue-cache',type=Path,required=True,help='Output directory of replay.py')
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--csc',default='csc');p.add_argument('--mono',action='store_true')
    a=p.parse_args();catalogue=a.catalogue_cache.resolve();cache=a.cache.resolve();cache.mkdir(exist_ok=True,parents=True)
    exe=cache/'FlagCounts.exe'
    subprocess.run([a.csc,'-nologo','-optimize+','-out:'+str(exe),HERE/'FlagCounts.cs'],check=True)
    for s in ('eight','negative','positive'):
        subprocess.run((['mono'] if a.mono else [])+[exe,'8' if s=='eight' else '9',catalogue/(s+'-parents.txt'),cache/(s+'-flags.txt')],check=True)
    result=aggregate(catalogue,cache)
    if result!=json.loads((HERE/'flag-reference.json').read_text()):raise ValueError('Flag census differs from reference')
    (cache/'flag-identity.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
