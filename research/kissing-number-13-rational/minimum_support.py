"""Verify the minimum-support rational 48-point extension in the displayed basis."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json

root = Path(__file__).resolve().parent
raw = (root / "1154.txt").read_bytes()
assert sha256(raw).hexdigest() == "e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41"
scale = 4*241*121
points = []
for line in raw.splitlines():
    p = tuple(map(int, line.split()))
    if max(map(abs,p[:12])) != 38:
        assert all(x%11 == 0 for x in p)
        points.append(tuple(x//11 * (scale//4) for x in p))
assert len(points) == 1106
for i in range(12):
    for s in (-1, 1):
        for t in (-1, 1):
            v = [0]*13
            if s*t == 1:
                denominator = 241
                v[i], v[-1] = 209*s, 120*t
            else:
                denominator = 121
                v[i], v[(i+1)%12], v[-1] = 104*s, 15*t, 60*t
            points.append(tuple(x*(scale//denominator) for x in v))
all_points = set(points)
assert len(all_points) == 1154
assert all(tuple(-x for x in p) in all_points for p in points)
support = Counter(sum(x!=0 for x in p) for p in points[1106:])
assert support == {2:24, 3:24}
largest = -scale**2
tight = 0
for i,p in enumerate(points):
    assert sum(x*x for x in p) == scale**2
    for q in points[:i]:
        dot = sum(x*y for x,y in zip(p,q))
        assert 2*dot <= scale**2
        if i >= 1106:
            largest = max(largest, dot)
        tight += 2*dot == scale**2
assert tight == 59568 and 2*largest < scale**2
print(json.dumps({"points":len(points),"antipodal":True,"support_total":sum(k*v for k,v in support.items()),
    "extra_support_histogram":support,"contacts":tight,"extra_clearance":str(Fraction(1,2)-Fraction(largest,scale**2))}))
