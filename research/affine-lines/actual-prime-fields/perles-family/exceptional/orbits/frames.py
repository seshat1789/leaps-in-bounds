"""Projective equivalence for five exceptional Perles extensions. Standard Python 3."""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
import lzma
from pathlib import Path


CHECKSUM = '5df958572dbbabca83a2b8bc99d1df9e41576194e60ca160796d19240ce77c49'
ROWS = {4: (3680, 4600, 4942), 5: (3677, 4821)}
TRIPLES = sorted(combinations(range(10), 3), key=lambda t: t[::-1])


class Plane:
    def __init__(self, q):
        self.q = q
        if q == 4:
            # 0,1,t,t+1 encode F_2[t]/(t^2+t+1).
            self.add = [[a ^ b for b in range(4)] for a in range(4)]
            self.mul = ((0,0,0,0), (0,1,2,3), (0,2,3,1), (0,3,1,2))
        else:
            assert q == 5
            self.add = [[(a+b) % q for b in range(q)] for a in range(q)]
            self.mul = [[(a*b) % q for b in range(q)] for a in range(q)]
        self.neg = [self.add[a].index(0) for a in range(q)]
        self.inv = [None] + [self.mul[a].index(1) for a in range(1, q)]
        self.points = ([(x,y,1) for x,y in product(range(q), repeat=2)] +
                       [(1,y,0) for y in range(q)] + [(0,1,0)])
        self.point_id = {}
        for i, point in enumerate(self.points):
            for scalar in range(1, q):
                self.point_id[tuple(self.mul[scalar][v] for v in point)] = i

    def det(self, x, y, z):
        add, mul, neg = self.add, self.mul, self.neg
        parts = []
        for i in range(3):
            j, k = (i+1) % 3, (i+2) % 3
            parts.append(mul[x[i]][add[mul[y[j]][z[k]]][neg[mul[y[k]][z[j]]]]])
        return add[add[parts[0]][parts[1]]][parts[2]]


def incidence_matches(source, target, first_only=False):
    """Count all incidence-preserving bijections of two ten-element matroids."""
    sig = lambda edges: [sum(i in tri for tri in edges) for i in range(10)]
    a, b = sig(source), sig(target)
    if sorted(a) != sorted(b):
        return 0
    order = sorted(range(10), key=lambda i: a.count(a[i]))
    assigned = {}
    def extend():
        if len(assigned) == 10:
            return 1
        i = order[len(assigned)]
        total = 0
        for j in range(10):
            if a[i] != b[j] or j in assigned.values():
                continue
            if any((tuple(sorted((i,x,y))) in source) !=
                   (tuple(sorted((j,assigned[x],assigned[y]))) in target)
                   for x,y in combinations(assigned,2)):
                continue
            assigned[i] = j
            total += extend()
            del assigned[i]
            if first_only and total:
                break
        return total
    return extend()


def canonical(plane, points):
    """Normalize every ordered projective frame and return the least image and its frequency."""
    mul, inv = plane.mul, plane.inv
    det = [[[plane.det(x,y,z) for z in points] for y in points] for x in points]
    best, count = None, 0
    for a,b,c,d in permutations(range(10), 4):
        if not det[a][b][c]:
            continue
        coords = (det[d][b][c], det[a][d][c], det[a][b][d])
        if 0 in coords:
            continue
        u,v,w = (inv[e] for e in coords)
        # Cramer's rule sends a,b,c to the coordinate axes and d to [1:1:1].
        key = tuple(sorted(plane.point_id[(mul[u][det[i][b][c]],
                                           mul[v][det[a][i][c]],
                                           mul[w][det[a][b][i]])] for i in range(10)))
        if best is None or key < best:
            best, count = key, 1
        elif key == best:
            count += 1
    assert best is not None
    return best, count


def verify(archive):
    data = archive.read_bytes()
    assert sha256(data).hexdigest() == CHECKSUM
    words = lzma.decompress(data).decode('ascii').splitlines()
    for q, rows in ROWS.items():
        plane = Plane(q)
        targets = {i: {tri for tri, flag in zip(TRIPLES, words[i]) if flag == '0'} for i in rows}
        automorphisms = {i: incidence_matches(z,z) for i,z in targets.items()}
        roots = [t for t in range(q) if plane.mul[t][t] == plane.add[1][t]]
        previous = None
        for t in roots:
            base = [(1,0,0),(0,1,0),(1,t,0),(t,1,0),(0,0,1),(1,0,1),(0,1,1),(1,t,1),(t,1,1)]
            base_ids = {plane.point_id[x] for x in base}
            orbits = defaultdict(dict)
            for x in plane.points:
                if plane.point_id[x] in base_ids:
                    continue
                pts = base+[x]
                zeros = {tri for tri in TRIPLES if plane.det(*(pts[i] for i in tri)) == 0}
                ids = [row for row, pattern in targets.items() if incidence_matches(zeros,pattern,True)]
                assert len(ids) <= 1
                if ids:
                    row = ids[0]
                    key, stabilizer = canonical(plane,pts)
                    reps, n = orbits[row].setdefault(key, ([],stabilizer))
                    assert n == stabilizer
                    reps.append(x)
            control = {i: {key:n for key,(_,n) in choices.items()} for i,choices in orbits.items()}
            if previous is not None:
                assert previous == control
            else:
                for i in rows:
                    choices = orbits[i]
                    stabilizers = sorted(n for _,n in choices.values())
                    assert all(automorphisms[i] % n == 0 for n in stabilizers)
                    labelled = sum(automorphisms[i]//n for n in stabilizers)
                    expected = {3680:(12,2), 4600:(1,2), 4942:(1,2), 3677:(2,1), 4821:(1,1)}
                    assert (stabilizers, labelled) == ([expected[i][0]], expected[i][1])
                    print(i, 'root', t, 'incidence automorphisms', automorphisms[i],
                          'stabilizers', stabilizers, 'label-preserving classes', labelled)
                    for reps, n in choices.values():
                        print('  placements in one orbit', reps)
            previous = control
        assert previous and set(previous) == set(rows)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so the certificate checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    verify(parser.parse_args().catalogue)
