"""Reconstruct Lean evidence for 27 disks from the eight certificate files.

Usage: python generate.py PATH_TO_EXTRACTED_CERTIFICATES EMPTY_BUILD_DIRECTORY
The code assembles proof terms. Its output is untrusted until checked by Lean.
"""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import permutations
import hashlib, json, lzma, subprocess, sys

if __name__ != '__main__' or len(sys.argv)!=3:
    raise SystemExit(__doc__)
if not __debug__:
    raise SystemExit('Run with Python assertions enabled.')
src=Path(__file__).parent.resolve()
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
inputs=json.loads((src/'inputs.json').read_bytes())

def digest(path):
    with path.open('rb') as f:
        h=hashlib.sha256()
        for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
        return h.hexdigest()

for filename,checksum in inputs['checks'].items():
    if digest(root/filename)!=checksum:
        raise ValueError(f'wrong input hash: {filename}')
out.mkdir(exist_ok=True,parents=True)
if any(out.iterdir()):raise ValueError(f'Expected an empty build directory: {out}')
here=out/'scratch'
here.mkdir()

# Row indices are untrusted hints. The geometry and all coefficients of
# a row have to match the Lean lemmas that actually supply this gate.
codes={tuple(r):n for n,(r,i,j,ids) in enumerate(inputs['rows'])}
registry0=[(i,j,None,tuple(ids)) for r,i,j,ids in inputs['rows']]

AX=range(3)
LABEL=[(a,b,n-a-b) for n in (5,4) for a in range(n+1) for b in range(n-a+1)]
def slot(i,a):return i+36*a

def row(term):
    k,i,j,a,*tail=term
    u,v=slot(i,a),slot(j,a)
    if k=='axis':
        if i<21<=j:return ('edge',u,v)
        if i<21 and j<21:return ('dom',u,v)
        if i>=21 and j>=21:return ('dom',v,u)
        return tuple(term)
    if k=='turn':
        if i>j:return ('turn',slot(j,tail[0]),u)
        return ('turn',u,slot(j,tail[0]))
    return (k,u,v,slot(i,tail[0]),slot(j,tail[0]))

def readTerm(t):
    k,i,j,a,*tail=t
    if k in ('axis','turn'): return row(t)
    b,=tail
    if i<21<=j: return row(t)
    if i>=21>j:
        assert k=='cut'
        return ('reverseCut',slot(j,a),slot(i,a),slot(j,b),slot(i,b))
    w,z=(4,1) if k=='cut' else (15,4)
    d=[x-y for x,y in zip(LABEL[i],LABEL[j])]
    assert d[a]==1
    other=d.index(-1)
    if i>=21:i,j=j,i
    return ('sideA' if b==other else 'sideB',w,z,slot(i,a),slot(j,a),slot(j,other),slot(i,other))

B=1<<96
C=1+B**36+B**72
BASE=B**108+128*((B**108-1)//(B-1))
def word(r):
    kind,*args=r
    if kind in ('sideA','sideB'):w,z,*args=args
    i,j,*tail=[B**a for a in args]
    if kind=='edge': return BASE+i+j-C
    if kind=='turn': return BASE+C-i-j
    if kind=='dom':return BASE+i-j
    k,l=tail
    if kind=='cut':return BASE+4*(i+j)+k+l-5*C
    if kind=='sharp':return BASE+15*(i+j)+4*(k+l)-19*C
    if kind=='reverseCut':return BASE+4*C-4*(i+j)-k-l
    if kind=='sideA':return BASE+w*i+z*l-w*j-z*(k+C)
    if kind=='sideB':return BASE+w*i+z*(k+j)-w*j-z*(l+i)
    raise ValueError(r)

def write_dictionary():
    def choose(pos,bit):
        if pos>=len(codes):return '0'
        if bit<0:return 'literal'+str(pos)
        return f'(bif Nat.testBit i {bit} then {choose(pos+(1<<bit),bit-1)} else {choose(pos,bit-1)})'
    body='namespace K27\n\n'
    body+='\n'.join(f'def literal{n} : ℕ := 0x{word(r):x}' for r,n in codes.items())
    body+='\n\ndef table (i : ℕ) : ℕ :=\n  '+choose(0,9)+'\n\nend K27\n'
    header="import LeapsInBounds.Proofs.Packing27.Logic\n\n/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/\n\n\n"
    (directory/'Dictionary.lean').write_bytes((header+body).encode())

def payload(leaf,mapping):
    n=len(leaf)//2
    terms=[(mapping[i],w) for i,w in zip(leaf[:n],leaf[n:])]
    chosen=min(terms,key=lambda t:t[1])
    terms.remove(chosen)
    base,w=chosen
    if w>1:terms.append((base,w-1))
    value=base
    required=1<<base
    for i,w in terms:
        assert 0<w<1<<54 and i<1024
        value=(value<<64)|((w-1)<<10)|i
        required|=1<<i
    return (len(terms),value),required

def records(batch):
    # The final source, internally numbered 9, is file 08 in the public archive.
    path=root/f'certificate-{8 if batch==9 else batch:02}.jsonl.xz'
    terms=[]
    splits=[]
    with lzma.open(path,'rb') as f:
        next(f)
        for line,buf in enumerate(f,2):
            k,s,ts,ss,leaves,t=json.loads(buf)
            terms.extend(ts)
            splits.extend(ss)
            if k!=6:continue
            yield line,s,terms,splits,leaves,t

def compile_one(xs):
    line,s,ts,ss,ll,t=xs
    mapping={}
    cache={}
    states={}
    steps=[]
    info=[]
    def atom(j):
        if j not in mapping:mapping[j]=codes[readTerm(ts[j])]
        return mapping[j]
    def emit(key,make):
        if key in states:return states[key]
        live,required=make()
        idx=len(steps)
        steps.append(key)
        info.append((live,required))
        states[key]=idx,live,required
        return states[key]
    def apply(i,children):
        a,b,_,ids=registry0[i]
        assert ids[0]==i
        assert len(children)==len(ids)
        if len(children)>1:
            for (_,_,q),id in zip(children,ids):
                if not q>>id&1:return children[ids.index(id)]
        def fold():
            active=(1<<a)|(1<<b)
            req=0
            for (_,u,r),id in zip(children,ids):
                active|=u
                req|=r&~(1<<id)
            return active,req
        return emit((1,i,*[u[0] for u in children]),fold)
    def visit(node):
        if isinstance(node,int):
            if node not in cache:
                l=ll[node]
                for j in l[:len(l)//2]:atom(j)
                data,req=payload(l,mapping)
                cache[node]=emit((0,*data),lambda:(0,req))
            return cache[node]
        children={atom(i):visit(c) for i,c in zip(ss[node[0]],node[1:])}
        ids=registry0[next(iter(children))][3]
        assert set(ids)==set(children)
        return apply(ids[0],[children[id] for id in ids])
    result=visit(t)
    for i in range(result[2].bit_length()):
        if result[2]>>i&1:result=apply(i,[result])
    assert result[2]==0 and result[1]&sum(1<<i for i in s)==result[1]
    included=set()
    def mark(i):
        if i in included:return
        included.add(i)
        if steps[i][0]==1:
            for child in steps[i][2:]:mark(child)
    mark(result[0])
    order=sorted(included)
    remap={j:i for i,j in enumerate(order)}
    out=[]
    for i in order:
        if steps[i][0]==0:out.append(steps[i])
        else:out.append((*steps[i][:2],*[remap[j] for j in steps[i][2:]]))
    assert order[-1]==result[0]
    uses=Counter(j for row in out if row[0]==1 for j in row[2:])
    sizes=[]
    script=[]
    checkpoints=0
    for i,step in enumerate(out):
        size=1 if step[0]==0 else sum(sizes[j] for j in step[2:])
        script.append(step)
        if i+1<len(out) and (size>=96 or (size>=12 and uses[i]>1)):
            script.append((2,*info[order[i]]))
            checkpoints+=1
            size=0
        sizes.append(size)
    return result[1],script

def dump(batch,record):
    line=record[0]
    s,steps=compile_one(record)
    text=f'{batch} {line} {s} {len(steps)}\n'
    text+=''.join(' '.join(map(str,row))+'\n' for row in steps)
    return text,sum(r[0]==0 for r in steps),len(steps)

def labels(k):
    return [(a,b,n-a-b) for n in (k-1,k-2) for a in range(n+1) for b in range(n-a+1)]
def bits(s):return [j for j in range(36) if s>>j&1]
def mask(indices):return sum(1<<j for j in set(indices))
pp=[[LABEL.index(tuple(u[t] for t in seq)) for u in LABEL] for seq in permutations(range(3))]
def orbit(s):
    return {mask(p[i] for i in bits(s)) for p in pp}

def maps(k,support):
    src=labels(k)
    for sign in [1,-1]:
        low=[min(sign*src[j][a] for j in support) for a in AX]
        n=sum(low)+(6-k if sign==1 else 6+k-3)
        for i in range(n+1):
            for j in range(n-i+1):
                shift=(i,j,n-i-j)
                p={q:LABEL.index(tuple(sign*src[q][a]-low[a]+shift[a] for a in AX)) for q in support}
                yield p,sign

def transformed(record,p,sign):
    line,s,ts,ss,ll,t=record
    used={j for l in ll for j in l[:len(l)//2]}
    def scan(x):
        if isinstance(x,int):return
        used.update(ss[x[0]])
        for u in x[1:]:scan(u)
    scan(t)
    mt=[None]*len(ts)
    for j in used:
        kind,i,h,*args=ts[j]
        a,b=p[i],p[h]
        if sign==-1 and kind!='turn':a,b=b,a
        mt[j]=(kind,a,b,*args)
    return line,sorted(p.values()),mt,ss,ll,t

def all_moved():
    stats=inputs['representatives']
    extras=set()
    for a,b,s,*_ in stats:
        coords=list(zip(*[LABEL[i] for i in bits(s)]))
        if sum(map(min,coords))>0 or sum(map(max,coords))<=9:
            extras.add((a,b))
    used=set()
    for a in (1,3):
        last=max(b for i,b in extras if a==i)
        with lzma.open(root/f'certificate-{a:02}.jsonl.xz','rb') as f:
            next(f)
            ts=[];ss=[]
            for b,raw in enumerate(f,2):
                if b>last:break
                k,s,t,c,ll,tree=json.loads(raw)
                ts.extend(t);ss.extend(c)
                if k==6 and (a,b) not in extras:continue
                for p,sign in maps(k,s):
                    target=mask(p.values())
                    if target in used or (k==6 and target==mask(s)):continue
                    used.update(orbit(target))
                    yield transformed((b,s,ts,ss,ll,tree),p,sign)

def cycle_records():
    l=dict(inputs['edges'])
    count=0
    for s,path in inputs['cycles']:
        terms=[]
        for i,j in zip(path,path[1:]+path[:1]):
            u,v=sorted([i,l[i]])
            assert u//3<21<=v//3 and u%3==v%3
            terms.append(('axis',u//3,v//3,u%3))
            if l[i]//3!=j//3:
                u,v=sorted([l[i],j])
                terms.append(('turn',u//3,v//3,u%3,v%3))
        count+=1
        yield count,bits(s),terms,[],[list(range(len(terms)))+[1]*len(terms)],0

def base():
    seen=set()
    out=[]
    rows={}
    total=0
    for category,source in [(10,cycle_records()),(11,all_moved())]:
        for idx,r in enumerate(source,1):
            s=mask(r[1])
            if s in seen:continue
            rec=(idx,*r[1:])
            buf,n,c=dump(category,rec)
            actual=int(buf.splitlines()[0].split()[2])
            assert actual & s == actual
            out.append(buf)
            total+=n
            for t in orbit(actual):
                seen.add(t)
                rows[t]=[category,idx,actual]
        print('base',category,'images',len(seen),'total',len(out),'leaves',total)
    (here/'base.in').write_bytes(''.join(out).encode())
    (here/'base.json').write_text(json.dumps(rows,sort_keys=True))
    (here/'short.json').write_text(json.dumps(sorted(rows)))

def make():
    stats=inputs['representatives']
    possible=json.loads((here/'base.json').read_bytes())
    refs={int(t):source for t,source in possible.items()}
    for batch,row,s in stats:
        for t in orbit(s):refs.setdefault(t,[batch,row,s])
    print('Mask count',len(refs),'unique sets before coverage',len(set(tuple(e) for e in refs.values())))
    for t,(a,b,s) in refs.items():assert t in orbit(s)
    (here/'possible.json').write_text(json.dumps(sorted(refs)))
    (here/'refs.json').write_text(json.dumps(refs,sort_keys=True))
    print(Counter(t.bit_count() for t in refs))

build=out
directory=build/'LeapsInBounds/Proofs/Packing27'
data=build/'data'
prefix='LeapsInBounds.Proofs.Packing27.'
options="""set_option Elab.async false
set_option maxHeartbeats 0
set_option maxRecDepth 8192
"""

def write_module(name,dependencies,command):
    imports=''.join('import '+prefix+dep+'\n' for dep in dependencies)
    (directory/f'{name}.lean').write_bytes((imports+'\n'+options+command).encode())

def selected(want):
    with (here/'base.in').open('rb') as f:
        for header in f:
            a,b,s,n=map(int,header.split())
            lines=[next(f) for j in range(n)]
            if (a,b) in want:yield header+b''.join(lines),sum(t.startswith(b'0 ') for t in lines)
    for a in sorted(set(a for a,b in want if a<10)):
        for rec in records(a):
            if (a,rec[0]) not in want:continue
            buf,leaves,steps=dump(a,rec)
            yield buf.encode(),leaves

def permutation(s,t):
    indices=bits(s)
    for r,p in enumerate(pp):
        if all((t>>p[i])&1 for i in indices):return r
    raise ValueError(f'no symmetry {s} -> {t}')

def prepare(limit=37000):
    for d in [directory,data]:d.mkdir(exist_ok=True,parents=True)
    refs=json.loads((here/'refs.json').read_bytes())
    essential=json.loads((here/'essential.json').read_bytes())
    want=defaultdict(list)
    for t in sorted(essential):
        a,b,s=refs[str(t)]
        want[a,b].append(t)
    print('Targets',len(essential),'origins',len(want),flush=True)
    manifest=[];found=set()
    buf=bytearray();trans=bytearray();items=[]
    count=size=total=0
    def save():
        nonlocal count,size,total
        name=f'Block{len(manifest)+1:03}'
        for key,body in [(name,buf),('Transfer'+name[5:],trans)]:
            (data/(key+'.in')).write_bytes(body)
        a,b=items[0][:2]
        write_module(name,['Builder'],
            f'run_cmd Lean.Elab.Command.liftCoreM <| K27.Direct.generate "data/{name}.in"\n'
            f'#print axioms K27.block_{a}_{b}\n')
        manifest.append(dict(name=name,leaves=count,steps=size,length=len(buf),sha256=hashlib.sha256(buf).hexdigest(),
            images=trans.count(b'\n'),transfer_sha256=hashlib.sha256(trans).hexdigest(),records=items.copy()))
        total+=count
        print(name,len(items),count,'leaves',len(buf),'bytes',total,'cumulative',flush=True)
        items.clear();buf.clear();trans.clear()
        count=size=0
    for raw,leaves in selected(want):
        a,b,s,n=map(int,raw.partition(b'\n')[0].split())
        if items and count+leaves>limit:save()
        assert (a,b) not in found
        found.add((a,b))
        buf.extend(raw)
        items.append([a,b,s,leaves,n])
        count+=leaves;size+=n
        for t in want[a,b]:
            r=permutation(s,t)
            trans.extend(f'{t} {a} {b} {s} {r}\n'.encode())
    if items:save()
    assert found==set(want)
    assert sum(m['images'] for m in manifest)==len(essential)==len(set(essential))
    (data/'manifest.json').write_bytes(json.dumps(manifest,separators=(',',':')).encode())
    images()
    print('Complete',len(manifest),'modules',len(found),'proofs',total,'leaves')

def imageof(transfer):
    n=int(transfer[8:])
    return 'Transfer001' if n==1 else f'Images{(n-2)//10+1:03}'

def images():
    groups=defaultdict(list)
    for row in json.loads((data/'manifest.json').read_bytes()):
        transfer='Transfer'+row['name'][5:]
        groups[imageof(transfer)].append(transfer)
    for name,inputs in groups.items():
        write_module(name,['TransferBuild']+['Block'+key[8:] for key in inputs],
            ''.join(f'run_cmd Lean.Elab.Command.liftCoreM <| K27.TransferBuild.generate "data/{key}.in"\n' for key in inputs))

def rows():
    with (here/'cover.jsonl').open('rb') as f:
        for i,b in enumerate(f):
            tag,p,a,k,*row=json.loads(b)
            if tag==2:assert len(row)%2==1 and k>0 and all(j<i for j in row[2::2])
            elif tag==0:assert len(row)==1
            else:assert tag==3 and k==1 and row
            yield i,tag,p,a,k,row

def witness_files(blocks):
    owner={}
    for name in blocks:
        with (data/f'{name}.in').open('rb') as f:
            for b in f:
                t=int(b.split()[0])
                assert t not in owner
                owner[t]=imageof(name)
    return owner

def chunk(name,ids,body,deps):
    raw=body if isinstance(body,bytes) else bytes(body)
    (data/f'{name}.in').write_bytes(raw)
    exports=','.join(map(str,ids))
    write_module(name,['CoverBuild',*sorted(deps)],f'run_cmd Lean.Elab.Command.liftCoreM <| K27.CoverBuild.generateChunk "data/{name}.in" #[{exports}] 128\n')
    print(name,len(deps),'imports',raw.count(b'\n'),'nodes',len(ids),'exports',flush=True)
    return dict(name=name,sha256=hashlib.sha256(raw).hexdigest(),roots=ids,dependencies=sorted(deps),count=raw.count(b'\n'))

def coverage():
    blocks=['Transfer'+rec['name'][5:] for rec in json.loads((data/'manifest.json').read_bytes())]
    owner=witness_files(blocks)
    need=set()
    used=set()
    pieces=[]
    exports={}
    body=bytearray()
    last=-1
    for i,tag,p,a,k,row in rows():
        for t in (row if tag==3 else row[:1]):
            need.add(owner[t]);used.add(t)
        if tag==2:
            for j in row[2::2]:
                if j<=last:need.add(exports[j])
        body.extend((' '.join(map(str,(i,tag,p,a,k,*row)))+'\n').encode())
        if k>=8:
            name=f'Cover{len(pieces)+1:03}'
            pieces.append(chunk(name,[i],body,need))
            exports[i]=name
            body.clear();need.clear()
            last=i
    assert used==set(owner)
    assert (i,p,a,k)==(last,0,2**36-1,9) and tag==2
    assert set(row[2::2])==set(exports)-{i}
    write_module('Conclusion',[exports[i]],f'''
namespace K27
open LeapsInBounds.CircleInTriangle

/-- No equilateral triangle with side below 12 + 2√3 contains 27
closed unit disks with pairwise disjoint interiors. -/
theorem lower_twenty_seven : RadicalLowerBound 27 [(12,1),(2,3)] 1 :=
  byPartition lost_{i}

end K27
#print axioms K27.lower_twenty_seven
#print axioms Disk27.upper_twenty_seven
''')
    (data/'coverage.json').write_bytes(json.dumps(pieces,indent=2).encode())

directory.mkdir(parents=True)
for mod in 'DiskCertificates Arithmetic Coefficients Geometry Logic Symmetry Pairs Gates Builder TransferBuild CoverBuild'.split():
    destination=directory.parent if mod=='DiskCertificates' else directory
    # Keep proof hashes stable when a checkout uses Windows line endings.
    body=(src/(mod+'.lean')).read_bytes().replace(b'\r\n',b'\n')
    (destination/(mod+'.lean')).write_bytes(body)
write_dictionary()
base()
make()
subprocess.run([sys.executable,str(src/'PartitionGen.py'),str(here/'possible.json'),
    '--sample','2','--one-limit','12','--two-limit','0',
    '--witnesses',str(here/'essential.json'),'-o',str(here/'cover.jsonl')],check=True)
prepare()
coverage()
reference=json.loads((src/'digests.json').read_bytes())
different=[name for name,expected in reference.items() if digest(out/name)!=expected]
if different:raise ValueError(f'Unexpected file digests: {different}')
print(f'All {len(reference)} reference digests match. Next compile the Lean modules and run the project checker.')

