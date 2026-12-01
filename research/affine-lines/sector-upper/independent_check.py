"""Independently list compatible signed rows using fundamental rays and perturbations."""
import itertools,json,sys,zipfile,random
from collections import Counter
from pathlib import Path
import numpy as np
from itertools import combinations
def neg(v): return tuple(-x for x in v)
def det(a,b,c):
    return sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3))
def sign(x): return (x>0)-(x<0)
def bracket(word):
    d={}
    for s,(i,j,k) in zip(word,((i,j,k) for k in range(2,9) for j in range(1,k) for i in range(j))):
        for a,b,c in ((i,j,k),(j,k,i),(k,i,j)):
            d[a,b,c]="+0-".index(s)*-1+1
            d[b,a,c]=-d[a,b,c]
    return lambda i,j,k:d.get((i,j,k),0)
def states_at(p, others, chi):
    states=set()
    for j in others:
        base=tuple(chi(p,i,j) for i in others)
        k=next(i for i in others if chi(p,j,i))
        perturb=tuple(chi(p,i,k) for i in others)
        for word in (base,tuple(a or b for a,b in zip(base,perturb)),tuple(a or -b for a,b in zip(base,perturb))):
            states.update((word,neg(word)))
    return sorted(states)
def signatures(word):
    chi=bracket(word);labels=tuple(range(9))
    rows=[]
    for p in labels:
        indices=tuple(i for i in labels if i!=p)
        short=states_at(p,indices,chi)
        rows.append([w[:p]+(0,)+w[p:] for w in short])
    # Fix global sign by the lexicographically smaller local row at pivot 0.
    partial=[()]
    catalog=[]
    for p in labels:
        classes={}
        table={}
        for w in rows[p]:
            if p==0 and neg(w)<w:continue
            base=w[:p]+w[p+1:]
            key=min(base,neg(base))
            if key not in classes:classes[key]=len(classes)
            table.setdefault(w[:p],[]).append((w,classes[key] if 0 not in base else -1))
        partial=[prev+(item,) for prev in partial for item in table.get(tuple(-entry[0][p] for entry in prev),())]
    return np.array([[entry[1] for entry in prev] for prev in partial],dtype=np.int8)
def check_rows(out,parents):
    wanted={0,230389,460000,460700,460777,460778}
    rows=[]
    for ix,(rec,chiro) in enumerate(zip(open(out),open(parents),strict=True)):
        if ix not in wanted:continue
        idx,e,f,s=map(int,rec.split())
        v=signatures(chiro.strip());assert len(v)==e
        hist=np.zeros(10,dtype=np.int64)
        for i,row in enumerate(v):
            u=np.count_nonzero((v[:i]==row)&(row>=0),axis=1)
            hist+=2*np.bincount(u,minlength=10)
        assert hist[8]==hist[9]==0 and sum(i*int(z) for i,z in enumerate(hist))==s
        rows.append([ix,e,s,hist.tolist()])
    return rows
def audit_words(points):
    rng=random.Random(3012)
    trials=0
    for _ in range(25):
        old=points[:9]
        new=[]
        while len(new)<4:
            if len(new)%2:
                p,q=rng.sample(old,2)
                v=tuple(a+b for a,b in zip(p,q))
            else:v=(rng.randrange(-11,12),rng.randrange(-11,12),1)
            if any(v) and all(any(v[i]*q[j]!=v[j]*q[i] for i,j in combinations(range(3),2)) for q in old+new):new.append(v)
        allpts=old+new
        def chi(i,j,k):return sign(det(allpts[i],allpts[j],allpts[k]))
        for a in range(9,12):
            oriented=states_at(a,tuple(range(a)),chi)
            for b in range(a+1,13):
                rows=lambda v,p:tuple(chi(p,i,v) for i in range(9) if i!=p)
                free=[]
                unequal=False
                for p in range(9):
                    x,y=rows(a,p),rows(b,p)
                    if y not in (x,neg(x)):unequal=True
                    if 0 not in x and y in (x,neg(x)):free.append(p)
                actual=tuple(chi(a,i,b) for i in range(a))
                assert actual in oriented
                possible=[w for w in oriented if all(w[i]==actual[i] for i in range(9) if i not in free)] if unequal else oriented
                cap=(1+2*(len(free)+a-9)) if unequal else 4*a
                assert len(possible)<=cap
                trials+=1
    return trials
if __name__=='__main__':
    rows=check_rows(sys.argv[1],sys.argv[2])
    sys.path.insert(0,str(Path(sys.argv[3]).parent))
    from emit_rational_eight_line_charts import matrices
    with zipfile.ZipFile(sys.argv[4]) as archive:
        it=matrices(archive)
        first=next(it)
        points=next(item for item in first if isinstance(item,list))
        trials=audit_words(points)
    print(json.dumps({"sample_rows":rows,"geometric_extension_checks":trials},indent=2))
