"""Exact reference for all full-dimensional faces, edges and nonoriginal vertices."""
from itertools import combinations
from math import gcd
from pathlib import Path
import json
import sys
import time

pairs=[(i,j) for j in range(9) for i in range(j)]
full=(1<<36)-1


def cross(a,b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def primitive(v):
    d=gcd(*v)
    if next(x for x in v if x)<0: d=-d
    return tuple(x//d for x in v),d>0


def cells(points):
    lines={}
    for k,(i,j) in enumerate(pairs):
        normal,forward=primitive(cross(points[i],points[j]))
        if normal not in lines: lines[normal]=[0,0,i,j]
        lines[normal][0 if forward else 1] |= 1<<k
    def signs(point):
        positive=zero=0
        incident=[]
        for line,(forward,reverse,*_) in lines.items():
            s=dot(line,point)
            if s: positive |= forward if s>0 else reverse
            else:
                zero |= forward|reverse
                incident.append(line)
        return positive,zero,incident
    def key(positive,zero):
        return min(positive,full^positive^zero),zero
    results=set()
    old=[signs(p) for p in points]
    def neighbors(pos,zero,incident,old_index=None):
        if old_index is None:
            results.add(key(pos,zero))
        for line in incident:
            forward,reverse,i,j=lines[line]
            old_pos,old_zero,_=old[j if i==old_index else i]
            for direction in (old_pos,full^old_pos^old_zero):
                edge=pos | (zero & direction)
                results.add(key(edge,forward|reverse))
                results.add(key(edge|forward,0))
                results.add(key(edge|reverse,0))
    for i,(p,z,incident) in enumerate(old): neighbors(p,z,incident,i)
    done=set()
    def finished(incident):
        for a,b in combinations(incident,2):
            done.add((min(a,b),max(a,b)))
    for _,_,incident in old: finished(incident)
    for a,b in combinations(sorted(lines),2):
        if (a,b) in done: continue
        p,z,incident=signs(cross(a,b))
        neighbors(p,z,incident)
        finished(incident)
    return results


def main(path):
    base=Path(__file__).parent
    checks=[]
    start=time.monotonic()
    for line in path.read_text().splitlines():
        idx,*values=map(int,line.split())
        assert len(values)==54
        vectors=[tuple(values[k:k+3]) for k in range(0,54,3)]
        a,b=cells(vectors[:9]),cells(vectors[9:])
        union=a|b
        checks.append([idx,len(a),len(b),len(union),sum(z!=0 for p,z in union)])
    (base/"reference-sample.json").write_text(json.dumps(checks))
    print("parents",len(checks),"a,b,union,nonface union",[sum(r[i] for r in checks) for i in range(1,5)],"seconds",round(time.monotonic()-start,1))

