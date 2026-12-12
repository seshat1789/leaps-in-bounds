"""One-command verification of a certificate for 17 points in a triangle.
Python 3.10+ standard library. See PROOF.md for the real-variable lemmas.
"""
from functools import lru_cache
from collections import Counter
import gzip, json, hashlib
from local_check import (
    check, verify as local_proof, centers, CORES, PERMS, LABELS, CORNERS, R, S, Path, isqrt)

ROOT=Path(__file__).resolve().parent
ALL=(1<<25)-1
FIXED=sum(1<<i for i in CORNERS)
V=4795137577
check(2*S*S-6*V>0 and (2*S*S-6*V)**2>3*S**4,'threshold')
check(V>=R*R and S==5*R,'scale')
NEAR=[centers(c,p)for c in CORES for p in PERMS]
IMAGES=[[LABELS.index(tuple(c[i] for i in p))for c in LABELS] for p in PERMS]

def members(m):
    while m:
        b=m&-m
        yield b.bit_length()-1
        m^=b

def box(i):
    if i in CORNERS:
        return tuple(S if x==4 else 0 for x in LABELS[i])*2
    tail=tuple(R*x for x in LABELS[i])
    return tail+tuple(R+x for x in tail)

def clip(u,k,t):
    # The other two upper (lower) bounds can tighten when the
    # lower (upper) bound at k is replaced, by the sum condition.
    v=list(u)
    a=(k+1)%3
    b=(k+2)%3
    v[k]=t
    if k<3:
        v[a+3]=min(v[a+3],S-t-u[b])
        v[b+3]=min(v[b+3],S-t-u[a])
    else:
        v[a]=max(v[a],S-t-u[b+3])
        v[b]=max(v[b],S-t-u[a+3])
    return v

def conflict(u,v):
    a,b,c=max(0,u[3]-v[0]),max(0,u[4]-v[1]),max(0,u[5]-v[2])
    d,e,f=max(0,v[3]-u[0]),max(0,v[4]-u[1]),max(0,v[5]-u[2])
    for x,y in ((a,e),(a,f),(b,d),(b,f),(c,d),(c,e)):
        check(x*x+y*y<=V+x*y,'insufficient pair bound',u,v,x,y)

def replay(mask,ops,stats):
    check(type(mask) is int and mask&FIXED==FIXED and 0<mask<=ALL and mask.bit_count()<=17,'mask',mask)
    check(type(ops) is list and ops,'tree')
    def axis(q,i,k,t):
        check(i in q and k<3 and q[i][k]<t<q[i][k+3],'split',i,k,t)
    def branch(pos,q):
        while pos<len(ops):
            x=ops[pos]
            pos+=1
            check(type(x) is int and 0<=x<1<<32,'word')
            tag=x>>27
            k=(x>>19)&7
            t=x&524287
            if tag<25:
                i,j=tag,(x>>22)&31
                check(j in q and j!=i and k<6,'trim indices')
                axis(q,i,k%3,t)
                conflict(clip(q[i],(k+3)%6,t),q[j])
                q[i]=clip(q[i],k,t)
                stats['trims']+=1
            elif tag==25:
                i,j=(x>>5)&31,x&31
                check(x==(25<<27)+(i<<5)+j and i!=j and i in q and j in q,'end pair')
                conflict(q[i],q[j])
                stats['pairs']+=1
                return pos
            elif tag==26:
                i=(x>>21)&31
                k&=3
                check(x==(26<<27)+(i<<21)+(k<<19)+t,'fork encoding')
                axis(q,i,k,t)
                stats['forks']+=1
                left=q.copy()
                left[i]=clip(q[i],k,t)
                pos=branch(pos,left)
                q[i]=clip(q[i],k+3,t)
            elif tag==27:
                z=x-(tag<<27)
                check(z<len(NEAR),'shape id')
                for i,p in NEAR[z].items():
                    check(i in q,'missing site',z,i)
                    for k,u in enumerate(p):
                        check(u-1699<=q[i][k]<=q[i][k+3]<=u+1699,'outside local bound',z,i,k)
                stats['shape_'+str(z)]+=1
                return pos
            else:
                raise ValueError('invalid opcode')
        raise ValueError('incomplete tree')
    check(branch(0,{i:box(i)for i in members(mask)})==len(ops),'trailing tree data')

def supports(masks):
    out=set()
    for m in masks:
        for p in IMAGES:
            out.add(sum(1<<p[i]for i in members(m))&~FIXED)
    return sorted(out,key=lambda a:(a.bit_count(),a))

def cover(masks):
    # At any partial omission mask d, one further omission is forced
    # inside every obstructing support disjoint from d.
    blocks=supports(masks)
    @lru_cache(None)
    def visit(d):
        for b in blocks:
            if b&d==0:
                if d.bit_count()<8:
                    for i in members(b):visit(d|(1<<i))
                return
        raise ValueError(('uncovered set of omissions',list(members(d))))
    visit(0)
    return {'images':len(blocks),'partial_omissions':visit.cache_info().currsize}

def verify(cert,data):
    local=local_proof(data)
    check(type(cert) is list and cert,'certificate')
    stats=Counter()
    for n,rec in enumerate(cert):
        check(type(rec) is list and len(rec)==2,'record',n)
        replay(*rec,stats)
    return dict(local=local,records=len(cert),**stats,**cover(m for m,_ in cert))

def read():
    return (json.loads(gzip.decompress((ROOT/'cover.json.gz').read_bytes())),
            json.loads((ROOT/'weights.json').read_bytes()))

if __name__=='__main__':
    report=verify(*read())
    report['sha256']={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ('cover.json.gz','weights.json')}
    print(json.dumps(report,indent=2))
