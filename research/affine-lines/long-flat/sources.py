"""Extract and validate the three published Fukuda--Miyata--Moriyama inputs."""
from hashlib import sha256
from itertools import combinations
from math import gcd,lcm
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

BASE="http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/"
ARCHIVES={
    "positive":("r_n9r3.zip","20110722081745","297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139"),
    "negative":("n_n9r6.zip","20110722081730","a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7"),
    "matrices":("realization93_mat.zip","20110722082205","da69eaf8a6d583e0d2872591864fdc7cd755e76f9866061d2a3b5094fc4a4289"),
}
T=[(a,b,c) for c in range(9) for b in range(c) for a in range(b)]
RICH=[tuple(T.index(t) for t in combinations(f,3)) for f in combinations(range(9),4)]
def acquire(kind,supplied,cache):
    name,stamp,digest=ARCHIVES[kind]
    p=supplied or cache/name
    if not supplied and not p.exists():
        url=f"https://web.archive.org/web/{stamp}id_/{BASE}{name}"
        with urlopen(url,timeout=180) as src:p.write_bytes(src.read())
    if sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError(f"{name} checksum failed")
    return p

def read_words(path):
    with ZipFile(path) as z:
        member,=z.namelist()
        return z.read(member).splitlines()

def dual(row):
    flip=bytes.maketrans(b"+-",b"-+")
    return bytes(flip[v] if (sum(t)-3)%2 else v for t,v in zip(T,reversed(row)))

def eligible(word):
    return word.count(b'0')>=4 and any(all(word[j]==48 for j in indices) for indices in RICH)

def columns(matrix):
    rows=[line.strip().split(b", ") for line in matrix]
    out=[]
    for j in range(9):
        values=[]
        for i in range(3):
            label,value=rows[i][j].split(b"=")
            if label!=f"v{i+1}{j+1}".encode():raise ValueError("matrix label")
            n,d=map(int,value.split(b"/"))
            if d<=0:raise ValueError("denominator")
            values.append((n,d))
        den=lcm(*(d for n,d in values))
        point=[n*(den//d) for n,d in values]
        g=gcd(*point)
        out.append([v//g for v in point])
    return out

def signature(points):
    out=[]
    for a,b,c in T:
        x,y,z=points[a];u,v,w=points[b];p,q,r=points[c]
        det=x*(v*r-w*q)+y*(w*p-u*r)+z*(u*q-v*p)
        out.append(43 if det>0 else 45 if det<0 else 48)
    return bytes(out)

def prepare(positive,negative,matrices,cache):
    pos=read_words(positive);neg=list(map(dual,read_words(negative)))
    assert len(pos)==len(set(pos))==460779 and len(neg)==len(set(neg))==274
    assert not set(pos).intersection(neg)
    from functools import lru_cache
    is_rich=lru_cache(None)(eligible)
    pattern=bytes.maketrans(b"-",b"+")
    requested={word:i for i,word in enumerate(pos) if is_rich(word.translate(pattern))}
    bad=[word for word in neg if is_rich(word.translate(pattern))]
    assert not bad
    cases={i:[s,None] for s,i in requested.items()}
    with ZipFile(matrices) as archive:
        for member in archive.namelist():
            with archive.open(member) as f:
                for header in f:
                    if not header.strip():continue
                    sign=next(f).strip()
                    matrix=[next(f) for _ in range(3)]
                    if sign not in requested:continue
                    index=requested[sign]
                    if b"sqrt" in b"".join(matrix):
                        assert index==456115
                        continue
                    pts=columns(matrix)
                    if signature(pts)!=sign or cases[index][1] is not None:raise ValueError("parent mismatch")
                    cases[index][1]=pts
    with (cache/'parents.txt').open('wb') as out:
        for i,(word,pts) in sorted(cases.items()):
            assert pts is not None or i==456115
            coords=b'' if pts is None else b' '.join(str(x).encode() for p in pts for x in p)
            out.write(word+b' '+coords+b'\n')
    return len(cases)
