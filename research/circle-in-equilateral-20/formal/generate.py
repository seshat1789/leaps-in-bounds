"""Convert the 20-disk certificate to proof terms checked by the Lean kernel.

No output from this generator is trusted. Every inequality, every positive
multiplier, and final cancellation are checked in Lean.
"""
from pathlib import Path
from collections import Counter
import gzip
import json
from itertools import permutations, combinations

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'certificate.json.gz'
AX = range(3)
LABEL = [(a,b,n-a-b) for n in (4,3) for a in range(n+1) for b in range(n+1-a)]
PERMS = [[LABEL.index(tuple(l[t] for t in p)) for l in LABEL] for p in permutations(AX)]
def slot(i,t):
    return 3*i+t+1

def bits(s):
    return [i for i in range(25) if s >> i & 1]

def mask(indices):
    return sum(1 << i for i in set(indices))

def row(term):
    k,i,j,a,*tail = term
    u,v = slot(i,a),slot(j,a)
    if k == 'axis':
        if i < 15 <= j: return ('edge',u,v)
        assert (i < 15) == (j < 15)
        return ('dom',u,v) if i < 15 else ('dom',v,u)
    if k == 'turn':
        return ('turn',*sorted([u,slot(j,tail[0])]))
    assert k == 'cut' and i < 15 <= j
    return ('cut',u,v,slot(i,tail[0]),slot(j,tail[0]))

def rows(tree):
    if isinstance(tree,dict):
        split = tuple(map(row,tree['split']))
        assert len(split)==len(tree['cases'])==2
        children = list(map(rows, tree['cases']))
        return dict(sorted(zip(split, children)))
    co = Counter()
    for r in tree: co[row(r[:-1])] += r[-1]
    return tuple(sorted(co.items()))

def trees():
    return [(holes,rows(t)) for holes,t in json.loads(gzip.decompress(DATA.read_bytes()))]

def leaves(t):
    if isinstance(t,dict):
        for v in t.values(): yield from leaves(v)
    else:
        yield t

def terms(t):
    if isinstance(t,dict):
        for key,v in t.items():
            yield key
            yield from terms(v)
    else:
        for r,w in t: yield r

def support(t):
    return mask((j-1)//3 for r in terms(t) for j in r[1:])

def coeff(r):
    op,*args = r
    scalar = dict(dom=[1,-1],turn=[-1,-1,1],edge=[1,1,-1],cut=[4,4,1,1,-5],
                  total=[1,1,1,-1],invtotal=[-1,-1,-1,1],nonneg=[1])[op]
    return zip(args+[0],scalar)

def expand(leaf):
    z=[0]*76
    def push(w,r):
        assert w > 0
        for i,v in coeff(r): z[i]+=v*w
    for r,w in leaf: push(w,r)
    pads=[]
    for j in range(1,76,3):
        m=max(z[j:j+3])
        for i in range(j,j+3):
            if z[i]<m:
                pads.append((('nonneg',i),m-z[i]))
        if m: pads.append((('invtotal' if m>0 else 'total',j,j+1,j+2),abs(m)))
    for r,w in pads: push(w,r)
    if z[0]<0:
        pads.append((('nonneg',0),-z[0]))
        push(-z[0],('nonneg',0))
    assert not any(z),z
    cost = sum(w*dict(dom=1,edge=2,turn=2,cut=10,nonneg=1,total=3,invtotal=3)[r[0]]
               for r,w in list(leaf)+pads)
    assert cost < 2**32
    return pads,cost

def fmt(r): return ' '.join(map(str,r))

def weak(r):
    op,j,*_ = r
    return dict(nonneg='n',total='s',invtotal='t')[op]+str(j)

def weak_def(r):
    op,j,*_ = r
    side = ' '.join(['(by decide)']*(len(r)-1))
    cond = 'm.x_nonneg '+str(j) if op=='nonneg' else 'm.x_sum '+str((j-1)//3)
    return (f'theorem {weak(r)} (m : Model) : Good m.x ({fmt(r)}) false :=\n'
            f'  {op}_ok {fmt(r[1:])} {side} ({cond} (by decide))\n')

def dual(n,leaf):
    pads,cost = expand(leaf)
    args = ' '.join(f'(h{i} : Good m.x ({fmt(r)}) true)' for i,(r,w) in enumerate(leaf))
    coeffs = [(w,f'h{i}') for i,(_,w) in enumerate(leaf)]
    last = min(coeffs)
    coeffs.remove(last)
    proof = last[1]
    if last[0]>1: coeffs.append((last[0]-1,last[1]))
    coeffs.extend((w,f'({weak(r)} m)') for r,w in pads)
    for w,h in reversed(coeffs): proof = f'(acc {w-1} {h} {proof})'
    return f'theorem d{n} (m : Model) {args} : False :=\n  close {proof} rfl\n'

acc = """theorem acc {x : ℕ → ℝ} {z t : Row} {s : Bool} (k : ℕ)
    (hz : Good x z s) (ht : Good x t true) : Good x (combine (k+1) z t) true :=
  step (k+1) (Nat.succ_pos k) hz ht
"""
