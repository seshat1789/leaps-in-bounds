"""Reproduce the two-disjoint-triples abstract census from the original nine-label sign archives."""
from argparse import ArgumentParser
from collections import Counter
import hashlib,json,subprocess,zlib
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).parent.resolve()
POSITIVE='297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139'
NEGATIVE='a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7'
TRIPLES=[(a,b,c) for c in range(9) for b in range(c) for a in range(b)]
def source(path,digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    with ZipFile(path) as archive:
        member,=archive.namelist()
        return [r for r in archive.read(member).splitlines() if r.count(b'0')==1]
def dual(word):
    flip=bytes.maketrans(b'+-',b'-+')
    return bytes(flip[v] if (sum(t)-3)%2 else v for t,v in zip(TRIPLES,reversed(word)))
def records(data):
    if len(data)%17:raise ValueError('Truncated census input')
    for i in range(0,len(data),17):yield data[i:i+17]
def merge(cache,seeds):
    bucketpaths=[cache/f'bucket-{i:03}.bin' for i in range(128)]
    metas=sorted((cache/'chunks').glob('*.json'),key=lambda f:int(f.stem));raw=parents=0
    for i,meta in enumerate(metas):
        data=json.loads(meta.read_text());parents+=data['parents'];raw+=data['raw']
        groups=[bytearray() for _ in bucketpaths]
        payload=meta.with_suffix('.bin').read_bytes()
        assert len(payload)==17*data['classes']
        for row in records(payload):groups[zlib.crc32(row[:16])&127].extend(row)
        for block,path in zip(groups,bucketpaths):
            with path.open('wb' if i==0 else 'ab') as out:out.write(block)
    assert (parents,raw)==(27700,16388462)
    eligiblesha=hashlib.sha256();allsha=hashlib.sha256();totals=Counter();seen=set()
    with (cache/'eligible.bin').open('wb') as out:
        for path in bucketpaths:
            previous=None
            for record in sorted(set(records(path.read_bytes()))):
                key=record[:16]
                if key==previous:raise ValueError('Inconsistent marking counts')
                previous=key;allsha.update(record);totals['abstract']+=1;totals['markings']+=record[16]
                if record in seeds:seen.add(record);continue
                totals['eligible']+=1;totals['eligibleMarkings']+=record[16]
                eligiblesha.update(record);out.write(record)
    assert seen==seeds and totals['markings']==27192398
    return dict(parents=parents,signedOccurrences=raw,**totals,abstractSha256=allsha.hexdigest(),
                eligibleSha256=eligiblesha.hexdigest())

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('positive','negative','forbidden','cache'):p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args();a.cache.mkdir(exist_ok=True,parents=True)
    good=source(a.positive,POSITIVE);bad=list(map(dual,source(a.negative,NEGATIVE)))
    assert (len(good),len(bad))==(27696,4)
    catalogue=a.cache/'parents.txt';catalogue.write_bytes(b'\n'.join(good+bad)+b'\n')
    seeddata=a.forbidden.read_bytes()
    expected=(HERE/'forbidden.sha256').read_text().strip()
    if hashlib.sha256(seeddata).hexdigest()!=expected:raise ValueError('Unexpected obstruction file hash')
    seeds=set(records(seeddata));assert len(seeds)==3379
    subprocess.run(['node',HERE/'enumerate.cjs',catalogue,a.cache/'chunks'],check=True)
    result=merge(a.cache,seeds)
    if result!=json.loads((HERE/'reference.json').read_text()):raise ValueError('Abstract replay differs from reference')
    (a.cache/'receipt.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
