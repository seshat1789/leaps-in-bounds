import json
from fractions import Fraction
from pathlib import Path
from math import comb, factorial
import argparse
import hashlib
parser = argparse.ArgumentParser(description='Bound real affine arrangements using signed symmetry restrictions.')
for name in ('tails', 'sectors', 'actions'):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
def checked(path, expected):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(data).hexdigest() == expected, path
    return data.decode('ascii')
tails_text = checked(args.tails, '66aeae61d32d77e28b715fe42daa53fe93f8326e4c2f67f3c27dcb9ee72a40be')
sectors_text = checked(args.sectors, '2d4ac76ae60a128cb2ec1b529ad876e302265739dedcc6426a3d2797d1b3d371')
actions_text = checked(args.actions, 'bef6911dede89d95dcf8b811f7cbd41c40dbd0918a64c53858c761e942a279d5')
tails = json.loads(tails_text)
actions = {}
for row in actions_text.splitlines():
    idx, count, maps = row.split()
    perms = [tuple((ord(c)-65)%9 for c in m) for m in maps.split(',')]
    assert len(set(perms)) == int(count)
    fix = sum(sum(i == p[i] for i in range(9)) for p in perms
              if any(i != p[i] for i in range(9)) and all(i==p[p[i]] for i in range(9)))
    actions[int(idx)] = Fraction(fix,len(perms))
total_e = 0
invol = Fraction(0)
for row in sectors_text.splitlines():
        i,e,_,_ = map(int,row.split())
        total_e += e
        invol += e * actions.get(i,0)
results = {}
for n in (10,11,12):
    k = n-1
    h = tails[str(n)]
    hist = h['histories']
    history_count = comb(n,9)*factorial(n-9)
    mass = Fraction(hist['goodweighted'] + hist['badweighted'],144*history_count)
    prev = tails.get(str(n-1),{}).get('histories',{})
    e_cap = total_e if n==10 else prev['good']+prev['bad']
    long_cycles = Fraction(k*(k-1)*e_cap, 4)
    swaps = 9*invol if n==10 else k*k*e_cap
    rich = 1
    for m in range(8,n+1):
        f = n+1-m
        d = comb(f,2)
        orders = factorial(d)*2**max(d-1,0)
        slots = 2*d+1
        rich += (n+1)*orders*comb(m+slots-1,m)
    bound = mass + long_cycles + swaps + rich
    results[n] = dict(identity=str(mass), sum_extension_upper=e_cap, long_cycles=str(long_cycles), involutions=str(swaps), rich=rich, upper=bound.numerator//bound.denominator)
print(json.dumps(results,indent=2))
