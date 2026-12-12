"""Generate the interval proofs and the exhaustive list of forbidden patterns.

Python only chooses which inequalities to use. The Lean proof checks every
interval step, every split, every reflection and the combinatorial cover.
"""
from pathlib import Path
from math import isqrt
from itertools import combinations, product
from collections import Counter
import json
import re

base = Path(__file__).resolve().parent
proof = base/'cases'
patterns = [4913, 766, 69939, 9011, 1655, 209459, 4471, 13167, 4595, 70111,
            210287, 9839, 13279, 89937, 210759, 511, 13566, 210039, 9591, 106385,
            30622, 40815, 1044735, 1029855, 1038255, 1031550, 1031805, 1031806,
            1007535, 1023919]
widths = [0,700,1500,2300,3000]

def axis(d):
    return 'true' if d else 'false'

def ids(mask):
    return [i for i in range(20) if mask >> i & 1]

def lean(xs):
    return '[' + ','.join(map(str,xs)) + ']'

def start(mask):
    q = {}
    for i in ids(mask):
        j,r = i%4,i//4
        box = [widths[j],widths[j+1],600*r,600*(r+1)]
        q[i] = [(x,'p%d.%d.%d'%(i,d//2+1,d%2+1)) for d,x in enumerate(box)]
    return q

def cleaned(lines,suffix):
    def names(s):
        return set(re.findall(r'\b[a-zA-Z][a-zA-Z0-9]*\b',s))
    need = names('\n'.join(suffix))
    keep = []
    for key,line in reversed(lines):
        if key in need:
            keep.append(line)
            need.update(names(line))
    return keep[::-1]+suffix

def table(q):
    if len(q)!=16:return
    labels = [None]*16
    for i,e in q.items():
        x,y = e[0][0]//800, e[2][0]//800
        if e[1][0]>800*x+600 or e[3][0]>800*y+600:return
        labels[x+4*y] = i
    if None not in labels:return labels

def tiled(q,labels):
    ans = ['refine finishGrid h '+lean(labels)+' ?_','refine four ?_ ?_ ?_ ?_']
    for y in range(4):
        ans.append('· refine four ?_ ?_ ?_ ?_')
        for x in range(4):
            i = labels[x+4*y]
            args = ' '.join(n for _,n in q[i])
            ans.append(f'  · exact slot {x} {y} {i} {args} (by decide)')
    return ans

def propagate(q,emit,order):
    # Prefer earlier bounds when they already suffice. This keeps chains
    # of nonbinding improvements out of the generated proofs.
    older = {}
    def relax(hi,lo,r):
        while hi[1] in older and older[hi[1]][0]-lo[0]<=r:
            hi=older[hi[1]]
        while lo[1] in older and hi[0]-older[lo[1]][0]<=r:
            lo=older[lo[1]]
        return hi,lo
    pairs = [(i,j,d) for j,i in combinations(q,2) for d in (0,2)]
    if order&1:pairs.reverse()
    if order&2:pairs.sort(key=lambda t:t[2],reverse=bool(order&4))
    for sweep in range(32):
        change = False
        for i,j,d in pairs:
            k = 2-d
            def span(a,b,u):
                return q[a][u+1][0]-q[b][u][0]
            m = max(span(i,j,k),span(j,i,k))
            if m>1000:continue
            r = isqrt(1000000-m*m)
            a,b = (j,i) if span(i,j,d)<=r else (i,j)
            if span(b,a,d)>r:continue
            lo,hi = q[b][d],q[a][d+1]
            lower,upper = lo[0]+r,hi[0]-r
            if lower<=q[a][d][0] and upper>=q[b][d+1][0] and span(a,b,d)>r:
                continue
            radius = isqrt(1000000-r*r)
            rev = relax(q[b][d+1],q[a][d],r)
            args = rev[::-1]+relax(q[a][k+1],q[b][k],radius)+relax(q[b][k+1],q[a][k],radius)
            g = emit('g',f'gap_step h {a} {b} {axis(d)} {r} '+' '.join(e[1] for e in args)+' (by decide)')
            if span(a,b,d)<=r:
                hi,lo = relax(hi,lo,r)
                return [f'exact clash {g} {hi[1]} {lo[1]} (by decide)']
            if lower>q[a][d][0]:
                key = emit('l',f'gapLo {g} {lo[1]}')
                if key!='_':older[key]=q[a][d]
                q[a][d] = (lower,key)
            if upper<q[b][d+1][0]:
                key = emit('u',f'gapHi {g} {hi[1]}')
                if key!='_':older[key]=q[b][d+1]
                q[b][d+1] = (upper,key)
            change = True
        labels = table(q)
        if labels:return tiled(q,labels)
        if not change:break
    return None

def branch(q,i,d,side,m,name):
    child = {a:row[:] for a,row in q.items()}
    child[i][d+side] = (m,name)
    return child

def choose(q,order):
    best = None
    def trial(_k,_line):return '_'
    for i,row in q.items():
        for d in (0,2):
            lo,hi = row[d][0],row[d+1][0]
            if hi-lo<2:continue
            m = (lo+hi)//2
            sizes = []
            for side in (0,1):
                child = branch(q,i,d,side,m,'_')
                if propagate(child,trial,order):
                    sizes.append(0)
                else:
                    sizes.append(sum((v[t+1][0]-v[t][0])**2 for v in child.values() for t in (0,2)))
            item = (sum(x>0 for x in sizes),sum(sizes),i,d,m)
            if best is None or item<best:best=item
    return best[2:]

def case(index,mask,order):
    counter = 0
    def fresh(prefix):
        nonlocal counter
        counter+=1
        return prefix+str(counter)
    def solve(q,depth):
        assert depth<32
        lines = []
        seen = {}
        def emit(key,term):
            if term in seen:return seen[term]
            name = fresh(key)
            lines.append((name,'have '+name+' := '+term))
            seen[term]=name
            return name
        end = propagate(q,emit,order)
        if end:return cleaned(lines,end)
        i,d,m = choose(q,order)
        children = [f'refine branch p {i} {axis(d)} {m} ?_ ?_']
        for side in (1,0):
            name = fresh('cut')
            sub = solve(branch(q,i,d,side,m,name),depth+1)
            if not any(re.search(r'\b'+name+r'\b',line) for line in sub):
                return cleaned(lines,sub)
            children+=['· intro '+name]+['  '+s for s in sub]
        return cleaned(lines,children)
    q = start(mask)
    heads = [('p'+str(i),f'have p{i} := initBox h {i} (by decide)') for i in q]
    body = cleaned(heads,solve(q,0))
    title = [f'public theorem pattern{index} : Banned {lean(q)} := by','  intro p h']
    return '\n'.join(title+['  '+line for line in body])

def motions(mask):
    original = ids(mask)
    for fx,fy in product((False,True),repeat=2):
        for k in (0,1,-1,2,-2,3,-3,4,-4):
            ls = [4*((4-i//4 if fy else i//4)+k)+(3-i%4 if fx else i%4) for i in original]
            if min(ls)>=0 and max(ls)<20:yield ls,fx,fy,k

def inventory():
    seen = set()
    for i,mask in enumerate(patterns):
        for ls,fx,fy,k in motions(mask):
            key = sum(1<<j for j in ls)
            if key not in seen:
                seen.add(key)
                yield ls,i,fx,fy,k

def module(name,imports,body):
    header = ['module','']+['public import LeapsInBounds.Proofs.C16.'+i for i in imports]
    lines = header+['','namespace LeapsInBounds.Proofs.C16','',body,'','end LeapsInBounds.Proofs.C16','']
    (proof/(name+'.lean')).write_bytes('\n'.join(lines).encode())

def main():
    proof.mkdir()
    variants = list(inventory())
    masks = [sum(1<<j for j in ls) for ls,*_ in variants]
    for missing in combinations(range(20),4):
        absent = sum(1<<j for j in missing)
        assert any(not absent & m for m in masks),missing
    print(len(variants),'forbidden images cover all 4845 choices',flush=True)
    stats = []
    blocks = []
    groups = []
    for i,m in enumerate(patterns):
        block = min((case(i,m,r) for r in (0,1,2,3,6,7)),key=len)
        data = (len(block.encode()),block.count('gap_step'),block.count('refine branch'),block.count('finishGrid'))
        stats.append(data)
        print(i,data,flush=True)
        if data[1]>=60:
            block = 'set_option maxHeartbeats 1500000 in\nset_option maxRecDepth 2048 in\n'+block
        if blocks and len('\n'.join(blocks))+len(block)>36000:
            groups.append(blocks)
            blocks=[]
        blocks.append(block)
    if blocks:groups.append(blocks)
    print('Totals',list(map(sum,zip(*stats))),len(groups),'files',flush=True)
    for i,group in enumerate(groups):
        module('Case'+str(i),['Core'],'\n\n'.join(group))
    (base/'counts.json').write_text(json.dumps(stats))
    (base/'images.json').write_text(json.dumps(variants))

if __name__=='__main__':main()
