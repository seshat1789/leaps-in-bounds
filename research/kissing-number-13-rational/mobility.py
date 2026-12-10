"""Verify an explicit contact-releasing arc for all 48 movable points, using integers only."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def require(test,reason):
    if not test:raise ValueError(reason)
def verify(witness):
    data=witness.read_bytes()
    require(hashlib.sha256(data).hexdigest()=="e3816c87cdb5346517826b1209ffc1779ba2ed1c4b7d73193f91e4834a240c41","Incorrect witness")
    vs=[tuple(map(int,line.split())) for line in data.splitlines() if line.strip()]
    require(len(set(vs))==len(vs)==1154 and all(len(v)==13 and dot(v,v)==1936 for v in vs),"Invalid source vectors")
    extra={i for i,v in enumerate(vs) if max(map(abs,v[:12]))==38}
    require(len(extra)==48,"Wrong extras")
    Q={}
    for i in extra:
        v=vs[i]
        j=next(k for k in range(12) if abs(v[k])==38)
        k=4*((j//4+1)%3)
        t=1 if v[-1]>0 else -1
        q=tuple(44*t if h==k else 0 for h in range(13))
        require(dot(q,q)==1936 and dot(q,v)==0,"Invalid rotation")
        Q[i]=q
    den=4097
    end=[tuple(4095*x+128*y for x,y in zip(v,Q[i])) if i in extra else tuple(den*x for x in v) for i,v in enumerate(vs)]
    require(all(dot(e,e)==1936*den**2 for e in end),"Wrong endpoint norms")
    min_slack=None
    tight_core=0
    affected=0
    released=0
    for i,j in combinations(range(len(vs)),2):
        a,b=vs[i],vs[j]
        p=dot(a,b)
        require(p<=968,"Invalid initial contacts")
        if i not in extra and j not in extra:
            tight_core+=p==968
            continue
        affected+=1
        if j not in extra:i,j=j,i;a,b=b,a
        # Derivative signs and a global chord bound for the full compact arc.
        if i not in extra:
            q=Q[j]
            if p==968:
                require(abs(a[-1])==44 and dot(a,q)==0,"Unexpected tight fixed neighbor")
            else:
                # cos(theta)*p <= max(0,p), sin(theta) <= 128/4097.
                upper=den*max(0,p)+128*max(0,dot(a,q))
                require(upper<968*den,"Arc may close a formerly slack fixed pair")
        elif p==968:
            require(Q[i]==tuple(-x for x in Q[j]) and dot(a,Q[j])==dot(b,Q[i])==0,"Bad tight moving pair")
        else:
            # 2 sin(theta/2) <= 2/64 since tan(theta_max/2)=1/64.
            # Dot changes by at most 2*(2/64)*44².
            require(16*p+1936 < 16*968,"No uniform slack on moving pair")
        if p==968:released+=1
        slack=968*den**2-dot(end[i],end[j])
        min_slack=slack if min_slack is None else min(min_slack,slack)
    minimum=Fraction(min_slack,1936*den**2)
    require(minimum==Fraction(1,4097),"Unexpected endpoint minimum")
    # The 1,106 labelled fixed vectors have full linear span. This implies
    # their pointwise orthogonal stabilizer is trivial. Check rank in F_101.
    basis={}
    for i,v in enumerate(vs):
        if i in extra:continue
        row=[x%101 for x in v]
        for j in sorted(basis):
            c=row[j]
            row=[(x-c*y)%101 for x,y in zip(row,basis[j])]
        if any(row):
            h=next(j for j,x in enumerate(row) if x)
            inv=pow(row[h],-1,101)
            basis[h]=[x*inv%101 for x in row]
    require(len(basis)==13,"Core does not span")
    return {"core":len(vs)-len(extra),"extra":len(extra),"core_contacts":tight_core,"pairs_touching_extras":affected,
            "released_initial_contacts":released,"minimum_normalized_endpoint_slack":str(minimum),
            "open_patch_dimension_with_core_fixed":len(extra)*12,"core_rank_mod_101":len(basis)}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("witness",nargs="?",type=Path,default=Path(__file__).resolve().parent/"1154.txt")
    print(json.dumps(verify(p.parse_args().witness),indent=2))
