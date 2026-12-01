"""Refine extension counts by the number of isolated labels and the horizon role."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from math import comb,ceil
import pickle,sqlite3
@lru_cache(maxsize=None)
def cells(n,h,e,v,L,Q):
    # Counts per *specified subset* of t isolated old vertices.
    b=n-h;d=n-1;l1=h*b;l2=comb(h,2);l0=L-l1-l2;q0=Q-2*(l1+l2)
    edge=[0,b*(L+3-d)-(Q-h*d),L+3-2*d,0,0]
    vertex=[0,b*l0-q0,l0+b*(b-1),3*b,3]
    for arr,total in ((edge,e),(vertex,v)):
        arr[0]=total-sum(comb(h,t)*arr[t] for t in range(1,min(4,h)+1))
        assert all(x>=0 for x in arr[:min(h,4)+1])
    return tuple((edge[t]+vertex[t],vertex[t]) for t in range(min(h,4)+1))
@lru_cache(maxsize=None)
def histories(h,f,e,v,L,Q):
    parts=cells(11,h,e,v,L,Q)
    single=Counter({(h+1,1):f})
    pair=Counter({(h+2,1,1):f*f})
    for t,(x,vertices) in enumerate(parts):
        if not x:continue
        ways=comb(h,t);single[h-t,0]+=ways*x
        pair[h+1-t,0,1]+=ways*x*f
        pair[h+1-t,1,0]+=ways*x*f
        for u,(y,_) in enumerate(parts):
            if not y:continue
            for k in range(max(t+u-h,0),min(t,u)+1):
                times=ways*comb(t,k)*comb(h-t,u-k)
                pair[h-(t+u-k),0,0]+=times*(x*y-(vertices if t==u==k else 0))
    assert sum(single.values())==f+e+v and sum(pair.values())==(f+e+v)**2-v
    return single,pair
def refined(cache,masses):
    buckets=defaultdict(Counter)
    with sqlite3.connect(cache/'transfer.sqlite') as db:
        for key,payload in db.execute('select shape,roles from parents'):
            m=masses[int(key,16)]
            for (labels,geo,c),num in pickle.loads(payload).items():buckets[labels,geo][c]+=m*num
    d12=Counter();r12=Counter();p13=Counter();t13=Counter();r13=Counter()
    w12=Counter();w13=Counter();wt=Counter();wf=Counter()
    for (labels,(f,e,v,L,Q,h)),bycolor in buckets.items():
        colors=Counter(labels);m=max(w/colors[c] for c,w in bycolor.items())
        if h==11:m=Fraction(458557589,11)
        single,pairs=histories(h,f,e,v,L,Q)
        for key,n in single.items():d12[key]+=ceil(m*n);w12[key]+=m*n
        for key,n in pairs.items():p13[key]+=ceil(m*n);w13[key]+=m*n
        k=h+1;face_mass=m*f/k
        r12[k,1]+=ceil(face_mass*k);r12[k,0]+=ceil(face_mass*(12-k))
        delta=11*L-Q
        f1=f+21+delta;e1=e+22+2*delta;v1=v+delta
        t13[k+1,1]+=ceil(face_mass*f1);wt[k+1,1]+=face_mass*f1
        for i,(nn,_) in enumerate(cells(12,k,e1,v1,L+11,Q+22)):
            t13[k-i,0]+=ceil(face_mass*comb(k,i)*nn);wt[k-i,0]+=face_mass*comb(k,i)*nn
        w=face_mass*f1/(k+1);wf[k+1]+=w
        r13[k+1,1]+=ceil(w*(k+1));r13[k+1,0]+=ceil(w*(12-k))
    def divide(a,b):return (a+b-1)//b if b else 0
    get12={};get13={}
    for s in range(12):
        m12=max(Fraction(w12[s,0],12-s),Fraction(w12[s,1],s) if s else Fraction())
        for hz in range(2):
            key=s,hz
            get12[key]=max(d12[key],r12[key],ceil(m12*(s if hz else 12-s)))
    for s in range(13):
        m13=wf[s]
        for hz in (0,1):
            nh=s if hz else 13-s
            if not nh:continue
            m13=max(m13,Fraction(wt[s,hz],nh))
            for aux in (0,1):
                na=(s-hz) if aux else (13-s-(1-hz))
                if na:m13=max(m13,Fraction(w13[s,hz,aux],nh*na))
        for hz in range(2):
            key=s,hz
            if hz and not s:
                get13[key]=0
                continue
            ni=p13[s,hz,0];i=p13[s,hz,1]
            cap=s-hz
            if (not cap and i) or (cap==12 and ni):raise ValueError('impossible auxiliary role')
            direct=max(divide(ni+i,12),divide(ni,12-cap),divide(i,cap))
            get13[key]=max(direct,t13[key],r13[key],ceil(m13*(s if hz else 13-s)))
    # s=12 and 13 are the uniform sectors; add their independent general-position lower separately.
    return dict(n11=sum(get12.values())+45438888365+1,n12=sum(get13.values())+6081237892789+1,
                n11_buckets={str(k):x for k,x in sorted(get12.items())},n12_buckets={str(k):x for k,x in sorted(get13.items())})


