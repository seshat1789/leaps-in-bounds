"""Reconstruct the rational 1,154-point kissing configuration from P13a.

Usage: python construct.py path/to/kissing-number-13-lower-1130.txt output.txt
"""
from hashlib import sha256
from pathlib import Path
import sys

BASE_SHA256 = "a58236fd8a0df1d8498360d9ac6768f69e83846304c891d98e4127849ed8d4ab"
WITNESS_SHA256 = "e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41"
BLOCK = ((19,-1,-1,0), (1,19,0,1), (1,0,19,-1), (0,-1,1,19))


def construct(raw):
    if sha256(raw).hexdigest() != BASE_SHA256:
        raise ValueError("The base file differs from the pinned P13a witness.")
    base = [tuple(map(int, line.split())) for line in raw.splitlines() if line.strip()]
    points = [tuple(11*x for x in v) for v in base if max(map(abs,v[:12])) < 4]
    assert len(points) == 1106
    for block in range(3):
        for row in BLOCK:
            for sign in (1, -1):
                for height in (22, -22):
                    v = [0]*12 + [height]
                    v[4*block:4*block+4] = [2*sign*a for a in row]
                    points.append(tuple(v))
    assert len(set(points)) == 1154
    return points


def main():
    source, output = map(Path, sys.argv[1:])
    points = construct(source.read_bytes())
    raw = "".join(" ".join(map(str,v))+"\n" for v in points).encode("ascii")
    assert sha256(raw).hexdigest() == WITNESS_SHA256
    assert all(sum(x*x for x in v)==1936 for v in points)
    tight = 0
    for i, v in enumerate(points):
        for w in points[:i]:
            dot = sum(x*y for x,y in zip(v,w))
            assert dot <= 968
            tight += dot == 968
    assert tight == 59640
    output.write_bytes(raw)
    print("1154 points, 665281 pairs, 59640 contacts; SHA-256", WITNESS_SHA256)


if __name__ == "__main__":
    main()
