"""Independent integer-scaled aggregation that explicitly enumerates isolated label subsets."""
from collections import Counter,defaultdict
from itertools import combinations
from functools import lru_cache
from fractions import Fraction
from math import lcm
import sqlite3,pickle,json,sys
from pathlib import Path
@lru_cache(maxsize=None)
def exact_choices(n,h,e,v,L,Q):
    # Enumerate each join touching a distinguished old isolated label.
    I=(1<<h)-1
    joins=[(1<<a)|(1<<b) for b in range(n) for a in range(min(b,h))]
    latent=L-len(joins);R=Q-2*len(joins)
    vert=Counter();edges=Counter()
    for i,a in enumerate(joins):
        support=a&I;size=support.bit_count()
        if size==2:
            vert[support]+=latent
            edges[support]+=L+3-2*(n-1)
        for b in joins[:i]:
            if a&b==0:vert[(a|b)&I]+=1
    for i in range(h):
        vert[1<<i]+=(n-h)*latent-R
        edges[1<<i]+=(n-h)*(L+3-(n-1))-(Q-h*(n-1))
    vert[0]=v-sum(vert.values());edges[0]=e-sum(edges.values())
    assert min(vert.values())>=0 and min(edges.values())>=0
    return {k:(edges[k]+vert[k],vert[k]) for k in set(edges)|set(vert)}
@lru_cache(maxsize=None)
def terms(g):
    f,e,v,L,Q,h=g
    cells=exact_choices(11,h,e,v,L,Q)
    single=Counter({(h+1,1):f});two=Counter({(h+2,1,1):f*f})
    for i,(p,vertex) in cells.items():
        iso=h-i.bit_count()
        single[iso,0]+=p;two[iso+1,1,0]+=f*p;two[iso+1,0,1]+=f*p
        for j,(q,_) in cells.items():two[h-(i|j).bit_count(),0,0]+=p*q-(vertex if i==j else 0)
    assert sum(single.values())==f+e+v and sum(two.values())==(f+e+v)**2-v
    delta=11*L-Q
    f2=f+21+delta
    ext=Counter({(h+2,1):f2})
    for a,(count,_) in exact_choices(12,h+1,e+22+2*delta,v+delta,L+11,Q+22).items():ext[h+1-a.bit_count(),0]+=count
    return single,two,ext,f2
def audit(cache,table):
    masses={int(k,16):Fraction(int(a),int(b)) for k,a,b in (r.split() for r in table.read_text().splitlines())}
    base=lcm(*(x.denominator for x in masses.values()));unit={k:int(base*x) for k,x in masses.items()}
    w=defaultdict(Counter)
    with sqlite3.connect(cache/'transfer.sqlite') as db:
        for key,data in db.execute('select shape,roles from parents'):
            m=unit[int(key,16)]
            for (labels,geo,c),n in pickle.loads(data).items():w[geo,labels][c]+=m*n
    weighted=[]
    for (g,labels),cs in w.items():
        if g[-1]==11:val=Fraction(458557589,11)
        else:
            ct=Counter(labels);val=max(Fraction(x,base*ct[c]) for c,x in cs.items())
        weighted.append((val,g))
    unit=lcm(*(v.denominator for v,g in weighted))*lcm(*range(1,14))**2
    ceil=lambda v,d=1:(v+unit*d-1)//(unit*d)
    integer=[Counter() for _ in range(5)];raw=[Counter() for _ in range(5)]
    def inc(branch,key,weight):
        integer[branch][key]+=ceil(weight);raw[branch][key]+=weight
    for val,g in weighted:
        m=val.numerator*(unit//val.denominator);f,e,v,L,Q,h=g
        ons,pairs,new,f2=terms(g)
        for key,num in ons.items():inc(0,key,m*num)
        for key,num in pairs.items():inc(1,key,m*num)
        mf=m*f//(h+1);mff=mf*f2//(h+2)
        for key,num in new.items():inc(2,key,mf*num)
        for n,i,mass,branch in ((12,h+1,mf,3),(13,h+2,mff,4)):
            inc(branch,(i,0),mass*(n-i));inc(branch,(i,1),mass*i)
    results={}
    for n in (12,13):
        bins={}
        for i in range(n):
            mult=[n-i,i]
            for horizon,k in enumerate(mult):
                if not k:bins[i,horizon]=0;continue
                key=i,horizon
                if n==12:
                    alts=[integer[0][key],integer[3][key]]
                    for other in (0,1):
                        if mult[other]:alts.append(ceil(raw[0][i,other]*k,mult[other]))
                else:
                    alts=[integer[2][key],integer[4][key],(integer[1][i,horizon,0]+integer[1][i,horizon,1]+11)//12]
                    for other in (0,1):
                        if not mult[other]:continue
                        alts.append(ceil(raw[2][i,other]*k,mult[other]))
                        alts.append(ceil(raw[4][i,other]*k,mult[other]))
                        for first in (0,1):
                            a=mult[first]-int(first==other)
                            if a:
                                alts.append(ceil(raw[1][i,other,first]*k,a*mult[other]))
                                if horizon==other:alts.append((integer[1][i,other,first]+a-1)//a)
                bins[key]=max(alts)
        results[n]=bins
    return results
if __name__=='__main__':
    cache,table,result=map(Path,sys.argv[1:])
    got=audit(cache,table);expected=json.loads(result.read_text())
    for n in (12,13):
        key='n'+str(n-1)+'_buckets';src=expected.get('isolate_buckets',expected)
        assert {str(k):x for k,x in got[n].items()}==src[key],(n,[(k,x,src[key].get(str(k))) for k,x in got[n].items() if x!=src[key].get(str(k))])
    print('Independent exhaustive subset arithmetic matches all 50 final buckets.')
