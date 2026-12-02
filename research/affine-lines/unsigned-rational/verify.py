"""Verify integer projective realization witnesses against the rank-three MMIB catalogue."""
import argparse
import hashlib
import itertools
import json
import lzma
from pathlib import Path

HERE=Path(__file__).resolve().parent
TRIPLES=sorted(itertools.combinations(range(10),3),key=lambda triple:triple[::-1])

def determinant(p,q,r):
    a,b,c=p
    d,e,f=q
    g,h,i=r
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)

def verify(catalogue,matrices):
    archive=catalogue.read_bytes()
    source=lzma.decompress(archive).decode('ascii').splitlines()
    compressed=matrices.read_bytes()
    rows=lzma.decompress(compressed).decode('ascii').splitlines()
    indices=set()
    dependences=0
    maximum=0
    for line in rows:
        index,*coordinates=map(int,line.split())
        if index in indices or not 0<=index<len(source) or len(coordinates)!=30:
            raise ValueError(f'Invalid index or matrix length in row {index}')
        indices.add(index)
        word=source[index]
        points=[coordinates[i:i+3] for i in range(0,30,3)]
        computed=''.join('0' if determinant(points[a],points[b],points[c])==0 else '*' for a,b,c in TRIPLES)
        if computed!=word:
            raise ValueError(f'Dependence mismatch in catalogue row {index}')
        # Every pair extends to a basis. This certifies rank three, no loops and no parallel labels.
        covered={pair for t,c in zip(TRIPLES,computed) if c=='*' for pair in itertools.combinations(t,2)}
        if len(covered)!=45:
            raise ValueError(f'Non-simple witness in row {index}')
        dependences+=computed.count('0')
        maximum=max(maximum,*(abs(x) for x in coordinates))
    return dict(catalogue_sha256=hashlib.sha256(archive).hexdigest(),
                matrices_sha256=hashlib.sha256(compressed).hexdigest(),
                matrices_bytes=len(compressed),positive_simple_classes=len(indices),
                determinants=120*len(indices),zero_determinants=dependences,
                maximum_absolute_entry=maximum,
                indices_sha256=hashlib.sha256(''.join(f'{i}\n' for i in sorted(indices)).encode()).hexdigest())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue',type=Path)
    args=parser.parse_args()
    result=verify(args.catalogue,HERE/'matrices.txt.xz')
    if result!=json.loads((HERE/'reference.json').read_text()):
        raise ValueError('Witness verification disagrees with the frozen reference')
    print(json.dumps(result,indent=2))
