"""Verify the weight-eight integer witness parts against a reproduced signed catalogue."""
import argparse
import gzip
import hashlib
import itertools
import json
import tempfile
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
TRIPLES=sorted(itertools.combinations(range(10),3),key=lambda tr:tr[::-1])


@lru_cache(maxsize=60000)
def weight(zeros):
    lines={}
    for i in zeros:
        tri=TRIPLES[i]
        for pair in itertools.combinations(tri,2):
            lines.setdefault(pair,set()).update(tri)
    return sum(len(f)-2 for f in {frozenset(s) for s in lines.values()})


def signed_word(p):
    col=[p[i:i+3] for i in range(0,30,3)]
    result=[]
    for a,b,c in TRIPLES:
        x,y,z=col[a];u,v,w=col[b];j,k,l=col[c]
        d=x*(v*l-w*k)-y*(u*l-w*j)+z*(u*k-v*j)
        result.append('+' if d>0 else '-' if d<0 else '0')
    return ''.join(result)


def make_buckets(abstract,tmp):
    source=abstract/'classes.jsonl'
    paths=[tmp/f'{i}.txt' for i in range(64)]
    handles=[p.open('wb') for p in paths]
    try:
        with source.open('rb') as records:
            for row in records:
                r=json.loads(row);key=r['key'];word=r['word']
                if len(key)!=48 or len(word)!=120 or weight(tuple(i for i,s in enumerate(word) if s=='0'))!=8:
                    raise ValueError(f'Invalid signed catalogue row {key}')
                bucket=hashlib.sha256(key.encode('ascii')).digest()[0]%64
                fields=(key,word,r['g'],r['marks'],r['F'],r['orbits'])
                handles[bucket].write((' '.join(map(str,fields))+'\n').encode('ascii'))
    finally:
        for h in handles:h.close()
    return paths


def exclusions(abstract):
    bad={}
    with (abstract/'historic-keys.txt').open() as records:
        for line in records:
            k,m=line.split()
            if k in bad:raise ValueError('Repeated historical signed key')
            bad[k]=int(m)
    return bad


def run(abstract,parts):
    bad=exclusions(abstract)
    totals={key:[0,0,0,hashlib.sha256()] for key in ('rational','nonreal')}
    with tempfile.TemporaryDirectory() as td:
        paths=make_buckets(abstract,Path(td))
        for group,part in enumerate(parts):
            filename=HERE/part['file']
            if hashlib.sha256(filename.read_bytes()).hexdigest()!=part['sha256']:
                raise ValueError('Witness part digest mismatch '+str(filename))
            n=0
            with gzip.open(filename,'rt',encoding='ascii') as matrix:
                for filepath in paths[8*group:8*group+8]:
                    previous=None
                    for row in sorted(filepath.read_bytes().splitlines()):
                        key,word,g,m,F,orb=row.decode('ascii').split()
                        if key==previous:raise ValueError('Duplicate signed class '+key)
                        previous=key
                        field='nonreal' if key in bad else 'rational'
                        if field=='nonreal':
                            if bad.pop(key)!=int(m):raise ValueError('Historical marking mismatch')
                        else:
                            ns=list(map(int,matrix.readline().split()))
                            if len(ns)!=30 or signed_word(ns)!=word:
                                raise ValueError('Integer determinant mismatch '+key)
                            n+=1
                        v=totals[field];v[0]+=1;v[1]+=int(m);v[2]+=int(orb)
                        v[3].update((' '.join((key,g,m,F,orb))+'\n').encode('ascii'))
                if matrix.readline() or n!=part['records']:raise ValueError('Witness part length mismatch')
    if bad:raise ValueError('Unknown signed historical keys')
    return {f:dict(classes=n,markings=m,chamberOrbits=v,sha256=h.hexdigest()) for f,(n,m,v,h) in totals.items()}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--abstract',type=Path,required=True)
    ap.add_argument('--output',type=Path,help='Optional classified JSONL table')
    a=ap.parse_args();ref=json.loads((HERE/'reference.json').read_text())
    actual=run(a.abstract,ref['parts'])
    if actual!=ref['fields']:raise ValueError('Field or orbit summary disagrees')
    if a.output:
        src=a.abstract/'classes.jsonl';bad=exclusions(a.abstract)
        if a.output.resolve() in (src.resolve(),(a.abstract/'historic-keys.txt').resolve()):
            raise ValueError('Choose an output path distinct from the inputs')
        with src.open('rb') as src,a.output.open('wb') as out:
            for line in src:
                r=json.loads(line);r['field']='nonreal' if r['key'] in bad else 'rational'
                out.write((json.dumps(r,separators=(',',':'))+'\n').encode('ascii'))
    print(json.dumps(actual,indent=2))
