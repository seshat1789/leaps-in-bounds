"""Verify labelled ten-point witnesses. Run python verify_witnesses.py beside witnesses.jsonl."""
from itertools import permutations
from pathlib import Path
import json

def add(x,y):
    return x[0]+y[0],x[1]+y[1]

def mul(x,y):
    return x[0]*y[0]+5*x[1]*y[1],x[0]*y[1]+x[1]*y[0]

def sign(x):
    a,b=x
    if a*b<0:
        return (1 if a>0 else -1)*(1 if a*a>5*b*b else -1)
    return (a+b>0)-(a+b<0)

def bracket(columns):
    total=(0,0)
    for p in permutations(range(3)):
        parity=sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))
        v=((-1)**parity,0)
        for i,j in enumerate(p):
            x=columns[i][j]
            v=mul(v,(x,0) if type(x) is int else x)
        total=add(total,v)
    return sign(total)

def verify(rows):
    assert len(rows)==314 and len({r['chi'] for r in rows})==314
    for i,r in enumerate(rows):
        cols=r['points']
        assert i==r['index'] and len(cols)==10 and all(len(c)==3 for c in cols)
        assert all(type(x) is int if i!=225 else
                   isinstance(x,list) and len(x)==2 and all(type(y) is int for y in x)
                   for c in cols for x in c)
        signs=''.join('0+-'[bracket((cols[a],cols[b],cols[c]))] for c in range(10)
                      for b in range(c) for a in range(b))
        assert signs==r['chi'],i
    # Orient and reorder a deletion of class 225 into the published Perles class.
    image=[3,2,8,7,1,6,9,5,4]
    mask=481
    cols=rows[225]['points']
    reduced=[]
    for c in range(9):
        for b in range(c):
            for a in range(b):
                t=(a,b,c)
                v=bracket(tuple(cols[image[i]] for i in t))
                if sum((mask>>i)&1 for i in t)%2:
                    v=-v
                reduced.append('0+-'[v])
    assert ''.join(reduced)==('0000++++++++++++0++++++++++0--+----++++++++0-+0---'
                              '+++0+++++++++++0++0--0+++++-++++++')
    print('Perles deletion agrees in all 84 signs.')
    print('314 labelled witnesses match all 37,680 determinants.')

if __name__=='__main__':
    verify([json.loads(s) for s in Path(__file__).with_name('witnesses.jsonl').read_text().splitlines()])

