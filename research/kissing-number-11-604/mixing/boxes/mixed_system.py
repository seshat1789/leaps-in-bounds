"""Reconstruct the mixed Station configuration and its rational outer halfspaces."""
from ast import literal_eval
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import struct
import zipfile

root = Path(__file__).resolve().parent
default_path = root.parent / "station.npz"


def original(path):
    assert sha256(path.read_bytes()).hexdigest() == "61b3a572ad194a3b97d8bcae8694d57ae676328a81ef0e4db95e57a2c9d44f37"
    with zipfile.ZipFile(path) as archive:
        raw = archive.read("config_coefficients.npy")
    assert raw[:8] == b"\x93NUMPY\x01\x00"
    offset = 10 + int.from_bytes(raw[8:10], "little")
    header = literal_eval(raw[10:offset].decode("ascii").strip())
    assert header == dict(descr="<i2", fortran_order=False, shape=(3,604,11,2))
    values = tuple(struct.iter_unpack("<22h",raw[offset:]))
    assert len(values) == 1812
    data = values[1208:1704] + values[496:604]
    head = sorted({i for r in data for i in range(11) if abs(r[2*i]) == 12})
    tail = sorted(set(range(11))-set(head))
    assert len(head) == 8
    return {(tuple(r[2*i] for i in head+tail),tuple(r[2*i+1] for i in head+tail)) for r in data}


def prepare(path=default_path,rad=1393,base=985):
    rows = original(path)
    assert len(rows) == 604 and 0 < rad**2 < 2*base**2
    pairs = sorted({tuple(i for i,v in enumerate(p[:8]) if v) for p,q in rows if any(q) and any(p)})
    assert len(pairs) == 4 and sorted(i for t in pairs for i in t)==list(range(8))
    for i in range(8):
        assert all((p[:i]+(-p[i],)+p[i+1:],q) in rows for p,q in rows)
    # Each coordinate sign flip in the head is allowed. Check moving any
    # maximal head coordinate to index zero and choosing either tail half.
    compact = {(p,q) for p,q in rows if min(p[:8])>=0}
    covered = set()
    for perm in permutations(pairs):
        for flips in product((0,1), repeat=4):
            ind = [0]*8
            for i,pair in enumerate(pairs):
                for j,k in enumerate(pair):
                    ind[k] = perm[i][j^flips[i]]
            for tail_sign in (-1,1):
                moved = {(tuple(p[i] for i in ind)+tuple(tail_sign*v for v in p[8:]),
                          q[:8]+tuple(tail_sign*v for v in q[8:])) for p,q in compact}
                if moved==compact:
                    covered.add((ind[0],tail_sign))
    assert covered == set(product(range(8),(-1,1)))
    frame = sorted({tuple(q[8:]) for p,q in compact if any(p) and any(q) and next(v for v in q if v)>0})
    assert len(frame)==3
    z = (0,)*11
    for u,v in combinations(frame,2):
        assert sum(a*a for a in u)==sum(b*b for b in v)==36 and sum(a*b for a,b in zip(u,v))==0
        for i,j in product((-1,1),repeat=2):
            assert (z,(0,)*8+tuple(i*a+j*b for a,b in zip(u,v))) in rows
    # Pure-tail rows give |(U t)_i|+|(U t)_j| <= 1/sqrt(2),
    # U a rotation. In particular every original tail coordinate lies in [-1,1].
    matrix = set()
    for p,q in compact:
        assert not any(q[:8])
        if any(q):
            assert not any(p[8:]) and (p,tuple(-v for v in q)) in rows
        matrix.add(tuple(base*a+rad*b for a,b in zip(p,q)))
    matrix = sorted(matrix)
    b = [6*base]*len(matrix)
    for j in range(1,8):
        matrix.append(tuple((k==j)-(k==0) for k in range(11)))
        b.append(0)
    return matrix,b
