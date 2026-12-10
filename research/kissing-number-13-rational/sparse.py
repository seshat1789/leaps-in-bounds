"""Generate the three-coordinate strict rational extension and check all pairs."""
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
raw = (here / "1154.txt").read_bytes()
assert sha256(raw).hexdigest() == "e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41"
points = []
for line in raw.splitlines():
    p = tuple(map(int, line.split()))
    if max(map(abs, p[:12])) != 38:
        assert all(x % 11 == 0 for x in p)
        points.append(tuple(67 * (x // 11) for x in p))
assert len(points) == 1106
for i in range(12):
    for s in (-1, 1):
        for t in (-1, 1):
            p = [0]*13
            p[i], p[(i+1) % 12], p[12] = 232*s, 24*t, 132*t
            points.append(tuple(p))
norm = 268**2
tight = 0
maximum_with_extra = -norm
for i, p in enumerate(points):
    assert sum(x*x for x in p) == norm
    for q in points[:i]:
        dot = sum(x*y for x,y in zip(p,q))
        assert 2*dot <= norm
        tight += 2*dot == norm
        if i >= 1106:
            maximum_with_extra = max(maximum_with_extra, dot)
assert len(set(points)) == 1154 and tight == 59568 and maximum_with_extra == 35824
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_bytes("".join(" ".join(map(str,p))+"\n" for p in points).encode("ascii"))
print("1154 points; 59568 contacts, all within the core; additional-pair clearance 11/8978")
