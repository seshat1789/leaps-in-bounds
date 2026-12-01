"""Check direct homogeneous biquadratic-final-polynomial contradictions."""
from collections import Counter
from itertools import combinations
LABELS=tuple(range(1,11))
TRIPLES=sorted(combinations(LABELS,3),key=lambda t:t[::-1])
INDICES={t:i for i,t in enumerate(TRIPLES)}

def terms(word,p,a,b,c,d):
    def bracket(t):
        index=INDICES[tuple(sorted(t))]
        return index,('0+-'.index(word[index]) if word[index]!='-' else -1)*(-1)**sum(x>y for x,y in combinations(t,2))
    result=[]
    for i,j,k,l,s in ((a,b,c,d,1),(a,c,b,d,-1),(a,d,b,c,1)):
        left,x=bracket((p,i,j));right,y=bracket((p,k,l))
        result.append(((left,right),s*x*y))
    return result

def verify(row):
    exponent=Counter();strict=False
    for p,a,b,c,d,high,low,declared,w in row['proof']:
        assert 1<=p<=10 and len(set([p,a,b,c,d]))==5
        assert type(w) is int and w>0 and high!=low and 0<=high<3 and 0<=low<3
        tr=terms(row['word'],p,a,b,c,d)
        h,l,other=tr[high][1],tr[low][1],tr[3-high-low][1]
        assert h and l==-h and other in (0,l) and declared==int(other!=0)
        strict|=bool(other)
        for i in tr[high][0]:exponent[i]+=w
        for i in tr[low][0]:exponent[i]-=w
    assert strict and not any(exponent.values())
