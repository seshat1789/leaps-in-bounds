"""Identify and construct projective-frame-rigid nine-point configurations from their brackets."""
from pathlib import Path
from itertools import combinations
from functools import lru_cache
from collections import Counter
import json,sys,hashlib
base=Path(__file__).resolve().parent

from cell_union import cross,dot,primitive,cells
triples=sorted(combinations(range(9),3),key=lambda t:t[::-1])
pairs=list(combinations(range(9),2))
def mask(sub):return sum(1<<i for i in sub)
frames=[(mask(f),f) for f in combinations(range(9),4)]
@lru_cache(maxsize=30000)
def build(zeros):
    lines={}
    for j in zeros:
        tri=triples[j]
        for pair in combinations(tri,2):lines[pair]=lines.get(pair,0)|mask(tri)
    rich=set(lines.values())
    if sum(sum(bool(L>>i&1) for L in rich)>=2 for i in range(9))<5:return
    for known,frame in frames:
        if any((known&L).bit_count()>2 for L in rich):continue
        steps=[]
        while known!=511:
            for i in range(9):
                if known>>i&1:continue
                joins=[L&known for L in rich if L>>i&1 and (L&known).bit_count()>=2]
                if len(joins)>=2:
                    supports=[tuple(j for j in range(9) if s>>j&1)[:2] for s in joins[:2]]
                    steps.append((i,*supports));known|=1<<i;break
            else:break
        if known==511:return frame,steps
def realize(word,frame,steps):
    v=[None]*9
    for i,coords in zip(frame,[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]):v[i]=coords
    for i,(a,b),(c,d) in steps:v[i]=primitive(cross(cross(v[a],v[b]),cross(v[c],v[d])))[0]
    constraints=[]
    for (a,b,c),s in zip(triples,word):
        det=dot(v[a],cross(v[b],v[c]));assert bool(det)==(s!='0')
        if det:constraints.append((mask((a,b,c)),(det<0)^(s=='-')))
    invert=next(x for x in range(512) if all((x&m).bit_count()%2==b for m,b in constraints))
    return [tuple(-t for t in p) if invert>>j&1 else p for j,p in enumerate(v)]
def suffixes(v):
    words=[]
    for positive,zero in cells(v):
        w=''.join('0' if zero>>i&1 else '+' if positive>>i&1 else '-' for i in range(36))
        words.append(min(w,w.translate(str.maketrans('+-','-+'))))
    return sorted(words)
src=Path(sys.argv[1]);assert hashlib.sha256(src.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd'
with (base/'rigid.jsonl').open('w',newline='\n') as out:
    count=0
    for idx,word in enumerate(src.read_text().splitlines()):
        if word.count('0')<10:continue
        plan=build(tuple(i for i,s in enumerate(word) if s=='0'))
        if plan:
            v=realize(word,*plan);out.write(json.dumps(dict(idx=idx,word=word,frame=plan[0],steps=plan[1],points=v,real=suffixes(v)))+'\n');count+=1
print(count,'rigid parents')
