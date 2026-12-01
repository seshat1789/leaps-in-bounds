"""Replay the abstract census and generate the complete proposed rational target stream."""
import argparse,contextlib,gzip,hashlib,heapq,json,subprocess,zlib
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from verify_obstructions import verify
HERE=Path(__file__).resolve().parent
SOURCES={
    'positive':('r_n9r3.zip','20110722081745','297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139'),
    'negative':('n_n9r6.zip','20110722081730','a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7')}
BASE='http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/'
T=[(a,b,c) for c in range(9) for b in range(c) for a in range(b)]
def acquire(key,file,cache):
    name,stamp,digest=SOURCES[key];path=file or cache/name
    if not file and not path.exists():
        with urlopen(f'https://web.archive.org/web/{stamp}id_/{BASE}{name}',timeout=180) as src:path.write_bytes(src.read())
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError(f'Checksum failed for {path}')
    with ZipFile(path) as z:
        member,=z.namelist();rows=z.read(member).splitlines()
    assert len(rows)==len(set(rows))==(460779 if key=='positive' else 274)
    return rows

def dual(row):
    flip=bytes.maketrans(b'+-',b'-+')
    return bytes(flip[v] if (sum(t)-3)%2 else v for t,v in zip(T,reversed(row)))

def records(stream):
    while record:=stream.read(16):
        if len(record)!=16:raise ValueError('Truncated key')
        yield record

def merge(chunks,cache,forbidden):
    # First partition the whole stream by a key hash; keep one bucket in RAM.
    paths=[cache/f'bucket-{i:03d}.bin' for i in range(128)]
    raw=parents=0
    files=sorted(chunks.glob('*.json'))
    for i,meta in enumerate(files):
        stats=json.loads(meta.read_text());raw+=stats['raw'];parents+=stats['parents']
        data=meta.with_suffix('.bin').read_bytes()
        assert len(data)==16*stats['classes']
        blocks=[bytearray() for _ in paths]
        for j in range(0,len(data),16):
            blocks[zlib.crc32(data[j:j+15])&127].extend(data[j:j+16])
        for p,block in zip(paths,blocks):
            with p.open('wb' if i==0 else 'ab') as out:out.write(block)
    assert raw==7496743 and parents==4382
    for p in paths:
        with p.open('rb') as f:keys=sorted(set(records(f)))
        if any(a[:15]==b[:15] for a,b in zip(keys,keys[1:])):raise ValueError('Conflicting marking counts')
        with p.open('wb') as out:out.writelines(keys)
    count=marks=bad=badmarks=0
    with contextlib.ExitStack() as stack,(cache/'all-abstract.bin').open('wb') as allout,(cache/'all-eligible.bin').open('wb') as good:
        streams=[stack.enter_context(p.open('rb')) for p in paths]
        for row in heapq.merge(*(records(f) for f in streams)):
            allout.write(row);count+=1;marks+=row[-1]
            if row in forbidden:bad+=1;badmarks+=row[-1]
            else:good.write(row)
    assert bad==len(forbidden)
    return dict(raw=raw,abstract=count,markings=marks,excluded=bad,excludedMarkings=badmarks,
                abstractSHA256=hashlib.sha256((cache/'all-abstract.bin').read_bytes()).hexdigest(),
                eligibleSHA256=hashlib.sha256((cache/'all-eligible.bin').read_bytes()).hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    for k in SOURCES:parser.add_argument('--'+k,type=Path)
    args=parser.parse_args();cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    pos=[w for w in acquire('positive',args.positive,cache) if b'0' not in w]
    neg=[dual(w) for w in acquire('negative',args.negative,cache) if b'0' not in w]
    assert len(pos)==4381 and len(neg)==1
    inp=cache/'parents.txt';inp.write_bytes(b'\n'.join(pos+neg)+b'\n')
    seeds=[]
    with gzip.open(HERE/'seed-proofs.jsonl.gz','rt',encoding='ascii') as f:
        for record in map(json.loads,f):verify(record);seeds.append(record['word'])
    assert len(seeds)==len(set(seeds))==242
    seedfile=cache/'seeds.txt';seedfile.write_bytes(('\n'.join(seeds)+'\n').encode())
    badfile=cache/'all-forbidden.bin'
    subprocess.run(['node',HERE/'obstructions.cjs',seedfile,badfile],check=True)
    with badfile.open('rb') as f:forbidden=set(records(f))
    chunks=cache/'chunks'
    subprocess.run(['node',HERE/'enumerate.cjs',inp,chunks],check=True)
    result=merge(chunks,cache,forbidden)
    print(json.dumps(result,indent=2));assert result==json.loads((HERE/'reference.json').read_text())
    (cache/'abstract-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
