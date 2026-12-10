"""Verify the projective symmetry and fixed-point counts for the free Perles extension."""
import argparse
from itertools import combinations, permutations
from pathlib import Path
import runpy


def verify(geometry):
    g = runpy.run_path(str(geometry))
    points, zero, one, t = g['POINTS'], g['ZERO'], g['ONE'], g['T']
    triples = {ids for ids in combinations(range(9), 3)
               if g['det'](*(points[i] for i in ids)) == zero}
    symmetries = set()
    for dirs in permutations(range(4)):
        # The horizon, origin, and the correspondence of outer points to directions are invariant.
        perm = dirs + (4,) + tuple(5+i for i in dirs)
        if all(tuple(sorted(perm[i] for i in tri)) in triples for tri in triples):
            symmetries.add(dirs)
    assert symmetries == {(0,1,2,3), (2,3,1,0), (1,0,3,2), (3,2,0,1)}
    # R(u) has columns (1,u) and (u,1); u=1-t is the conjugate root.
    u = one - t
    assert t*u == zero-one and t+u == one
    assert one-u*u == zero-u and u.norm() == -1
    # The fourth-order permutation within a single chart requires t=u.
    assert (t-u).norm() == -5
    lines = g['secants']()
    cuts = [(zero-c, a+b) for a,b,c in lines]  # [x:z] on the projective diagonal [x:x:z].
    bad = set()
    for point in cuts:
        # If both coefficients vanish modulo p, every nonzero one has norm divisible by p.
        primes = [g['prime_divisors'](v.norm()) for v in point if v != zero]
        assert primes
        bad |= set.intersection(*primes)
    def wedge(v, w):
        return v[0]*w[1] - v[1]*w[0]
    for v,w in combinations(cuts, 2):
        n = wedge(v,w).norm()
        if n:
            bad |= g['prime_divisors'](n)
    assert bad == {2,5}
    for label, vanishes, expected in [
        ('generic', lambda b: b == zero, 8),
        ('characteristic 2', lambda b: b.a % 2 == b.b % 2 == 0, 5),
        ('characteristic 5', lambda b: (b.a+3*b.b) % 5 == 0, 6)
    ]:
        reps = []
        for v in cuts:
            assert not all(vanishes(a) for a in v)
            if all(not vanishes(wedge(v,w)) for w in reps):
                reps.append(v)
        assert len(reps) == expected
        print(label, 'excluded points on the projective diagonal:', len(reps))
    generic, exceptional = g['cases']()
    constant = g['constant']
    for q, p, expected in [(4,2,0), (5,5,0), (9,3,4), (11,11,11),
                            (16,2,42), (19,19,79), (25,5,85)]:
        sizes = exceptional.get((p, 3 if p == 5 else None), generic)
        total = q*q - 14*q + constant(sizes)
        fixed = q + 1 - {2:5, 5:6}.get(p, 8)
        order = 4 if p == 5 else 2
        assert total + fixed == order * expected
        print('q', q, 'projective orbits', expected)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--geometry', type=Path,
                        default=Path(__file__).resolve().parents[1] / 'finite-count' / 'replay.py')
    verify(parser.parse_args().geometry)
