"""Pinned FMM sign catalogues and rank-six to rank-three dualization."""
import hashlib
from urllib.request import urlopen
from zipfile import ZipFile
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

