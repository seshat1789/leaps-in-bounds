"""Verify the affine action on row 6797 over all fields. Standard Python 3."""
import argparse
from hashlib import sha256
from itertools import combinations, permutations
import lzma
from math import gcd
from pathlib import Path
from typing import NamedTuple


class Quad(NamedTuple):
    """a+b*t with t^2=t+1."""
    a: int
    b: int = 0

    def __add__(self, other):
        return Quad(self.a+other.a, self.b+other.b)

    def __sub__(self, other):
        return Quad(self.a-other.a, self.b-other.b)

    def __mul__(self, other):
        return Quad(self.a*other.a+self.b*other.b,
                    self.a*other.b+self.b*other.a+self.b*other.b)

    def norm(self):
        return self.a**2 + self.a*self.b - self.b**2


Z, U, T = Quad(0), Quad(1), Quad(0,1)
AFFINE = [(Z,Z), (U,Z), (T,U), (U,T), (Z,U)]  # indexed cyclically by F_5
HORIZON = [(U,Z,Z), (Z,U,Z), (U,T,Z), (T,U,Z), (U,Z-U,Z)]
CHART = HORIZON[:4] + [(*AFFINE[i],U) for i in [0,1,4,3,2]] + HORIZON[4:]
CHART_TO_SOURCE = (0,1,4,2,7,9,5,8,6,3)
PAIRS = list(combinations(range(5), 2))


def det(u, v, w):
    a,b,c = u
    d,e,f = v
    g,h,i = w
    return a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)


def verify_chart(archive):
    triples = list(combinations(range(10), 3))
    zeros = set()
    for tri in triples:
        minor = det(*(CHART[i] for i in tri))
        assert minor.norm() in (-1, 0, 1)
        if minor == Z:
            zeros.add(tuple(sorted(CHART_TO_SOURCE[i] for i in tri)))
    if archive:
        data = archive.read_bytes()
        assert sha256(data).hexdigest() == '5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49'
        word = lzma.decompress(data).decode('ascii').splitlines()[6797]
        colex = sorted(triples, key=lambda x:x[::-1])
        assert word == ''.join('0' if tri in zeros else '*' for tri in colex)
    directions = {}
    for i,j in PAIRS:
        on_line = [h for h,v in enumerate(HORIZON) if det((*AFFINE[i],U), (*AFFINE[j],U), v) == Z]
        assert len(on_line) == 1
        directions.setdefault((i+j)%5, set()).add(on_line[0])
    assert len(set.union(*directions.values())) == 5
    assert all(len(v) == 1 for v in directions.values())


def abstract_actions():
    actions = set()
    for perm in permutations(range(5)):
        images = {}
        for i,j in PAIRS:
            images.setdefault((i+j)%5, set()).add((perm[i]+perm[j])%5)
        if all(len(x) == 1 for x in images.values()):
            actions.add(perm)
    expected = {tuple((a*i+b)%5 for i in range(5)) for a in range(1,5) for b in range(5)}
    assert actions == expected


def affine_errors(perm):
    # A projectivity preserving the unique five-point line is affine.
    # Images of indices 0,1,4 (the origin and two basis vectors) fix the affine map.
    origin, e, f = (AFFINE[perm[i]] for i in (0,1,4))
    assert abs(det((*origin,U), (*e,U), (*f,U)).norm()) == 1
    errors = []
    for i, (x,y) in enumerate(AFFINE):
        for k in range(2):
            actual = origin[k] + (e[k]-origin[k])*x + (f[k]-origin[k])*y
            errors.append(actual-AFFINE[perm[i]][k])
    return errors


def verify_actions():
    for a in range(1,5):
        divisors = []
        for b in range(5):
            perm = tuple((a*i+b)%5 for i in range(5))
            errors = affine_errors(perm)
            common = gcd(*(abs(x.norm()) for x in errors))
            assert common == (0 if a in (1,4) else 5)
            assert all((x.a+3*x.b)%5 == 0 for x in errors)
            divisors.append(common)
        print('multiplier', a, 'gcd of error norms for b=0,...,4:', divisors)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', nargs='?', type=Path)
    verify_chart(parser.parse_args().catalogue)
    abstract_actions()
    verify_actions()
