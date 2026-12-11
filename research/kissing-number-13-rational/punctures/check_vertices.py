"""Independent integer vertex audit for the punctured horizontal bound."""
from functools import reduce
from fractions import Fraction
from math import gcd
import json
import sys

dimension=13
origin=(0,)*dimension
def row(horizontal,height,rhs):
    return tuple(sum(horizontal[:j+1]) for j in range(12))+(height,-rhs)

cuts=[(1,2,9,10),(1,5,6,9),(1,6,7,8),(2,3,5,12),(3,4,6,7)]
inequalities=[row([15]+[0]*11,6,14),row([0]*12,2,1)]
inequalities += [row([int(i in ranks) for i in range(1,13)],0,1) for ranks in reversed(cuts)]
for fixed,radius in [(5,5),(1,3)]:
    inequalities += [row([1-2*(fixed<=j<fixed+radius) for j in range(12)],2,2)]

mode=sys.argv[1] if len(sys.argv)>1 else 'horizontal'
def rank_sum(ranks,height,rhs):
    return row([int(i in ranks) for i in range(1,13)],height,rhs)
if mode in ('pole-regular','pole-exceptional','middle-exceptional','middle-regular'):
    inequalities=[row([15]+[0]*11,6,14),rank_sum([1,2,7,10],0,1),
                  rank_sum([1,3,4,12],0,1),row([4]*9+[0]*3,0,9),
                  row([1]*5+[-1]*7,2,2)]
    if mode=='middle-exceptional':inequalities.append(row([2]*12,4,7))
    else:inequalities.append(row([-1]*3+[1]*9,2,2))
    if mode.startswith('middle'):inequalities.append(row([0]*12,2,1))
    elif mode=='pole-regular':inequalities.append(rank_sum([1,3,4],2,2))
    else:inequalities.extend((rank_sum([1,3,5],2,2),row([3]*4+[0]*8,8,8)))
else: assert mode=='horizontal'

# The axis inequality implies y1<=14/15 and the branch constraints imply z<=1.
# The simplex with sum of ordered gaps plus z at most 2 contains each feasible set.
facets=[tuple(-int(i==j) for i in range(13))+(0,) for j in range(13)]
facets.append((1,)*13+(-2,))
vertices={origin+(1,):(1<<13)-1}
for j in range(13):
    vertices[tuple(2*int(i==j) for i in range(13))+(1,)]=((1<<14)-1)^(1<<j)

cache={}
def edge(mask):
    if mask in cache:return cache[mask]
    cols=[j for j in range(13) if mask>>j&1==0]
    eq=[[r[j] for j in cols] for i,r in enumerate(facets[13:],13) if mask>>i&1]
    # Distinct candidate endpoints force rank at most len(cols)-1.
    rank=0
    for k in range(len(cols)):
        pivot=next((i for i in range(rank,len(eq)) if eq[i][k]),None)
        if pivot is None:continue
        eq[rank],eq[pivot]=eq[pivot],eq[rank]
        v=eq[rank]
        for i in range(rank+1,len(eq)):
            u=eq[i]
            if u[k]:
                g=gcd(u[k],v[k]);a=v[k]//g;b=u[k]//g
                eq[i]=[a*x-b*y for x,y in zip(u,v)]
        rank+=1
        if rank==len(cols)-1:break
    ans=rank==len(cols)-1
    cache[mask]=ans
    return ans

for r in inequalities:
    bit=1<<len(facets)
    remaining={}
    low=[];high=[]
    for v,a in vertices.items():
        s=sum(x*y for x,y in zip(r,v))
        if s<=0:remaining[v]=a if s else a|bit
        if s<0:low.append((v,a,s))
        if s>0:high.append((v,a,s))
    for v,a,s in low:
        for w,b,t in high:
            mask=a&b
            if mask.bit_count()<12 or not edge(mask):continue
            n=tuple(t*x-s*y for x,y in zip(v,w))
            g=reduce(gcd,n)
            vertex=tuple(x//g for x in n)
            assert vertex not in remaining
            remaining[vertex]=mask|bit
    vertices=remaining;facets.append(r)

unit=[]
best_other=Fraction(0)
for v in vertices:
    y=[sum(v[j:12]) for j in range(12)]+[v[12]]
    n=sum(j*j for j in y)
    assert n<=v[13]**2
    if n==v[13]**2:unit.append(v)
    else:best_other=max(best_other,Fraction(n,v[13]**2))
if mode=='horizontal':assert unit==[(0,0,0,1)+(0,)*9+(2,)]
elif mode.startswith('pole'):
    assert unit==[(0,)*12+(1,1)] and best_other==Fraction(3109,3136)
else:assert not unit and best_other==Fraction(125,128)
print(json.dumps({"mode":mode,"vertices":len(vertices),"unitVertices":len(unit),
                  "maximumOtherSquaredNorm":str(best_other),"commonRanksTested":len(cache)}))
